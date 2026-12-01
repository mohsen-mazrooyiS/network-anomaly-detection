"""
Feature engineering module for network anomaly detection.
Creates features from cleaned network logs for modeling and analysis.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from typing import List, Dict, Tuple, Optional
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
from collections import Counter, deque

logger = logging.getLogger(__name__)

FEATURE_VERSION = "1.0.0"

CATEGORICAL_COLS = ["protocol", "status_clean"]
TARGET_COL = "label"
TARGET_MAP = {"benign": 0, "malicious": 1}
ANOMALY_TYPES = ["port_scan", "ddos", "brute_force", "data_exfil"]

BASE_NUMERIC_FEATURES = [
    "port", "bytes_clean", "hour", "day_of_week", "is_weekend",
    "src_ip_freq", "dst_ip_freq", "port_freq", "protocol_freq",
]

ROLLING_WINDOWS = ["5min", "1H", "24H"]

def create_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create time-based features from event_timestamp."""
    df = df.copy()
    ts = df["event_timestamp"]
    df["hour"] = ts.dt.hour
    df["day_of_week"] = ts.dt.dayofweek
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
    df["month"] = ts.dt.month
    df["day_of_month"] = ts.dt.day
    return df

def create_frequency_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create frequency-based features for categorical entities."""
    df = df.copy()

    # Source IP frequency
    src_ip_counts = df["src_ip"].value_counts()
    df["src_ip_freq"] = df["src_ip"].map(src_ip_counts)

    # Destination IP frequency
    dst_ip_counts = df["dst_ip"].value_counts()
    df["dst_ip_freq"] = df["dst_ip"].map(dst_ip_counts)

    # Port frequency
    port_counts = df["port"].value_counts()
    df["port_freq"] = df["port"].map(port_counts)

    # Protocol frequency
    protocol_counts = df["protocol"].value_counts()
    df["protocol_freq"] = df["protocol"].map(protocol_counts)

    return df


def create_rolling_features(
    df: pd.DataFrame,
    windows: List[str] = None,
    groupby_col: str = "src_ip",
    value_col: str = "bytes_clean",
    time_col: str = "event_timestamp",
) -> pd.DataFrame:
    """Create rolling window features per group."""

    if windows is None:
        windows = ROLLING_WINDOWS

    df = df.copy()

    # Ensure timestamps are datetime
    df[time_col] = pd.to_datetime(df[time_col])

    # Preserve original row order
    df["_original_order"] = np.arange(len(df))

    # Sort by group and timestamp
    df = df.sort_values([groupby_col, time_col])

    for window in windows:

        if window.endswith("min"):
            period = window
        elif window.endswith("H"):
            period = window
        else:
            continue

        suffix = window

        def calculate_rolling(group):

            group = group.sort_values(time_col).copy()

            rolling = group.set_index(time_col)[value_col].rolling(
                window=period,
                closed="left"
            )

            group[f"{value_col}_mean_{suffix}"] = rolling.mean().values
            group[f"{value_col}_std_{suffix}"] = rolling.std().values
            group[f"{value_col}_min_{suffix}"] = rolling.min().values
            group[f"{value_col}_max_{suffix}"] = rolling.max().values
            group[f"{value_col}_count_{suffix}"] = rolling.count().values
            group[f"{value_col}_median_{suffix}"] = rolling.median().values

            return group

        df = (
            df.groupby(groupby_col, group_keys=False)
              .apply(calculate_rolling)
        )

    # Restore original row order
    df = (
        df.sort_values("_original_order")
          .drop(columns="_original_order")
          .reset_index(drop=True)
    )

    return df


def create_connection_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create connection-based behavioral features."""
    df = df.copy()
    df = df.sort_values(["src_ip", "event_timestamp"])

    def cumulative_unique(series):
        seen = set()
        counts = []

        for value in series:
            if pd.notna(value):
                seen.add(value)
            counts.append(len(seen))

        return pd.Series(counts, index=series.index)
    
    # Time since last connection per src_ip
    df["prev_ts"] = df.groupby("src_ip")["event_timestamp"].shift(1)
    df["time_since_last_conn"] = (
        df["event_timestamp"] - df["prev_ts"]
    ).dt.total_seconds()
    df["time_since_last_conn"] = df["time_since_last_conn"].fillna(-1)
    df = df.drop(columns=["prev_ts"])

    # Connection count per src_ip (cumulative)
    df["conn_count_cum"] = df.groupby("src_ip").cumcount() + 1

    # Cumulative unique destination ports
    df["unique_ports_cum"] = (
        df.groupby("src_ip")["port"]
        .transform(cumulative_unique)
    )

    # Cumulative unique destination IPs
    df["unique_dst_cum"] = (
        df.groupby("src_ip")["dst_ip"]
        .transform(cumulative_unique)
    )

    return df

def create_port_entropy_features(
    df: pd.DataFrame,
    windows: tuple[str, ...] = ("1H", "24H"),
    timestamp_col: str = "event_timestamp",
    port_col: str = "port",
) -> pd.DataFrame:
    """
    Calculate global rolling port entropy across all network events.

    For each event, entropy is calculated from all events in the
    preceding time window, regardless of src_ip.

    Only strictly earlier events are included.
    """

    result = df.copy()

    # Preserve original row order, including when the index is duplicated.
    result["_original_order"] = np.arange(len(result))

    result[timestamp_col] = pd.to_datetime(
        result[timestamp_col], utc=True
    )

    result = result.sort_values(timestamp_col).reset_index(drop=True)

    for window in windows:
        window_delta = pd.Timedelta(window)

        history = deque()
        port_counts = Counter()
        entropy_values = np.zeros(len(result), dtype=float)

        # Process all events sharing a timestamp as one batch.
        for timestamp, group in result.groupby(
            timestamp_col, sort=False
        ):
            cutoff = timestamp - window_delta

            # Remove events outside the rolling window.
            while history and history[0][0] < cutoff:
                _, old_port = history.popleft()
                port_counts[old_port] -= 1

                if port_counts[old_port] == 0:
                    del port_counts[old_port]

            # Calculate entropy using strictly earlier events.
            total = sum(port_counts.values())

            if total > 0:
                probabilities = np.array(
                    list(port_counts.values()), dtype=float
                ) / total

                entropy = -np.sum(
                    probabilities * np.log2(probabilities)
                )
            else:
                entropy = 0.0

            entropy_values[group.index] = entropy

            # Add current timestamp's events only after calculating
            # their entropy, so simultaneous events do not affect
            # one another.
            for port in group[port_col].dropna():
                port = str(port)
                history.append((timestamp, port))
                port_counts[port] += 1

        result[f"port_entropy_{window}"] = entropy_values

    # Restore original row order.
    result = (
        result.sort_values("_original_order")
        .drop(columns="_original_order")
    )

    return result

def encode_categorical(
    df: pd.DataFrame,
    cols: List[str] = None,
    encoders: Dict[str, LabelEncoder] = None,
    fit: bool = False,
) -> Tuple[pd.DataFrame, Dict[str, LabelEncoder]]:
    """Encode categorical features with LabelEncoder (handles unseen)."""
    if cols is None:
        cols = CATEGORICAL_COLS

    df = df.copy()
    encoders = encoders or {}

    for col in cols:
        if col not in df.columns:
            continue

        if fit or col not in encoders:
            le = LabelEncoder()
            values = df[col].fillna("UNKNOWN").astype(str).unique().tolist()
            if "UNKNOWN" not in values:
                values.append("UNKNOWN")
            le.fit(values)
            encoders[col] = le

        le = encoders[col]
        encoded_col = f"{col}_encoded"
        df[encoded_col] = df[col].fillna("UNKNOWN").astype(str).apply(
            lambda x: le.transform([x])[0] if x in le.classes_ else le.transform(["UNKNOWN"])[0]
        )

    return df, encoders

def prepare_target(df: pd.DataFrame, target_col: str = TARGET_COL) -> pd.DataFrame:
    """Prepare target variable."""
    df = df.copy()
    if target_col in df.columns:
        df["target"] = df[target_col].map(TARGET_MAP)
        df["target"] = df["target"].fillna(0).astype(int)

        # Also create anomaly_type target for multi-class
        if "anomaly_type" in df.columns:
            df["anomaly_type_target"] = df["anomaly_type"].map(
                {t: i for i, t in enumerate(ANOMALY_TYPES + ["benign"])}
            ).fillna(len(ANOMALY_TYPES)).astype(int)  # benign = last class
    return df

def temporal_split(
    df: pd.DataFrame,
    time_col: str = "event_timestamp",
    train_frac: float = 0.7,
    val_frac: float = 0.15,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split data temporally.

    Returns: (train_df, val_df, test_df)
    """
    df = df.sort_values(time_col).reset_index(drop=True)
    n = len(df)
    train_end = int(n * train_frac)
    val_end = int(n * (train_frac + val_frac))

    train_df = df.iloc[:train_end].copy()
    val_df = df.iloc[train_end:val_end].copy()
    test_df = df.iloc[val_end:].copy()

    logger.info(f"Temporal split: train={len(train_df)}, val={len(val_df)}, test={len(test_df)}")
    logger.info(f"Train range: {train_df[time_col].min()} to {train_df[time_col].max()}")
    logger.info(f"Val range: {val_df[time_col].min()} to {val_df[time_col].max()}")
    logger.info(f"Test range: {test_df[time_col].min()} to {test_df[time_col].max()}")

    return train_df, val_df, test_df

def select_model_features(df: pd.DataFrame, exclude_patterns: List[str] = None) -> List[str]:
    """Select feature columns for modeling."""
    if exclude_patterns is None:
        exclude_patterns = [
            "timestamp", "event_timestamp",
            "protocol", "status", "status_clean", "label",
            "target", "anomaly_type_target",
            "source_record_id", "composite_key", "prev_ts"
        ]

    feature_cols = []
    for col in df.columns:
        if any(pat in col for pat in exclude_patterns):
            continue
        if df[col].dtype in ["object", "datetime64[ns, UTC]"]:
            continue
        feature_cols.append(col)

    return feature_cols

def build_feature_pipeline(
    clean_df: pd.DataFrame,
    fit_encoders: bool = True,
    encoders: Dict = None,
) -> Dict:
    """
    Full feature engineering pipeline.

    Returns dict with:
    - X_train, y_train, X_val, y_val, X_test, y_test
    - encoders, feature_cols, feature_version
    """
    logger.info("Starting feature engineering...")
    print(">>> ENTERED BUILD_FEATURE_PIPELINE <<<")
    df = clean_df.copy()
    df = create_temporal_features(df)
    df = create_frequency_features(df)
    df = create_rolling_features(df)
    df = create_connection_features(df)
    df = create_port_entropy_features(df)
    df = prepare_target(df)
    df, encoders = encode_categorical(df, encoders=encoders, fit=fit_encoders)
    # Temporal split
    train_df, val_df, test_df = temporal_split(df)
    # Select features
    feature_cols = select_model_features(train_df)
    logger.info(f"Selected {len(feature_cols)} features")

    X_train = train_df[feature_cols].fillna(0)
    y_train = train_df["target"]
    X_val = val_df[feature_cols].fillna(0)
    y_val = val_df["target"]
    X_test = test_df[feature_cols].fillna(0)
    y_test = test_df["target"]

    logger.info(f"Train shape: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")
    logger.info(f"Class balance - Train: {y_train.mean():.3f}, Val: {y_val.mean():.3f}, Test: {y_test.mean():.3f}")

    return {
        "X_train": X_train, "y_train": y_train,
        "X_val": X_val, "y_val": y_val,
        "X_test": X_test, "y_test": y_test,
        "train_df": train_df, "val_df": val_df, "test_df": test_df,
        "encoders": encoders,
        "feature_cols": feature_cols,
        "feature_version": FEATURE_VERSION,
    }

def save_features(output_dir: Path, feature_data: Dict):
    """Save feature datasets and metadata."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for split in ["train", "val", "test"]:
            X = feature_data[f"X_{split}"]
            y = feature_data[f"y_{split}"]
            df = X.copy()
            df["target"] = y
            df.to_parquet(output_dir / f"{split}.parquet", index=False)
    df = feature_data[f"test_df"]
    df.to_parquet(output_dir / "df_test.parquet", index=False)
    joblib.dump(feature_data["encoders"], output_dir / "encoders.joblib")
    joblib.dump(feature_data["feature_cols"], output_dir / "feature_cols.joblib")

    import json
    schema = {
        "version": feature_data["feature_version"],
        "feature_columns": feature_data["feature_cols"],
        "categorical_features": CATEGORICAL_COLS,
        "target_column": "target",
        "target_mapping": TARGET_MAP,
        "anomaly_types": ANOMALY_TYPES,
    }
    with open(output_dir / "FEATURE_SCHEMA.json", "w") as f:
        json.dump(schema, f, indent=2)

    logger.info(f"Features saved to {output_dir}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    from data.cleaning import clean_network_logs, compute_file_hash

    df = pd.read_csv("network_logs_dirty.csv")
    batch_id = compute_file_hash(Path("network_logs_dirty.csv"))
    clean_df, _, _ = clean_network_logs(df, batch_id)

    feature_data = build_feature_pipeline(clean_df)
    save_features(Path("features"), feature_data)
    print("Feature engineering complete!")