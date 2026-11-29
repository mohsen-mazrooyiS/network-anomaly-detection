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
    """
    Create rolling window features per group (e.g., per src_ip).

    Args:
        df: DataFrame with event_timestamp, groupby_col, value_col
        windows: List of window strings like ["5min", "1H", "24H"]
        groupby_col: Column to group by (e.g., "src_ip")
        value_col: Numeric column to compute rolling stats on
        time_col: Timestamp column for windowing

    Returns:
        DataFrame with added rolling features
    """
    if windows is None:
        windows = ROLLING_WINDOWS

    df = df.copy()
    df = df.sort_values([groupby_col, time_col])

    for window in windows:
        if window.endswith("min"):
            period = pd.Timedelta(minutes=int(window[:-3]))
            suffix = window
        elif window.endswith("H"):
            period = pd.Timedelta(hours=int(window[:-1]))
            suffix = window
        else:
            continue

        print("\n--- ROLLING DEBUG ---")

        print("Group column:", groupby_col)
        print("Value column:", value_col)

        print("Duplicate columns:")
        print(df.columns[df.columns.duplicated()].tolist())

        print("Value column type:", type(df[value_col]))
        print("Value column dtype:", df[value_col].dtype)

        print("Value column preview:")
        print(df[value_col].head())

        print("Group column preview:")
        print(df[groupby_col].head())

        print("---------------------\n")
        rolled = (
            df.sort_values([groupby_col, time_col])
            .set_index(time_col)
            .groupby(groupby_col)[value_col]
            .rolling(
                window=period,
                closed="left"
            )
            .agg(["mean", "std", "min", "max", "count", "median"])
            .reset_index()
        )

        rolled.columns = [
            groupby_col, time_col,
            f"{value_col}_mean_{suffix}", f"{value_col}_std_{suffix}",
            f"{value_col}_min_{suffix}", f"{value_col}_max_{suffix}",
            f"{value_col}_count_{suffix}", f"{value_col}_median_{suffix}"
        ]

        df = df.merge(rolled, on=[groupby_col, time_col], how="left")

    return df

def create_connection_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Ensure chronological order within each source IP
    df = df.sort_values(["src_ip", "event_timestamp"]).copy()

    # Cumulative number of unique destination ports per source IP
    df["unique_ports_cum"] = (
        df.groupby("src_ip")["port"]
        .transform(lambda x: x.expanding().apply(
            lambda s: s.nunique(),
            raw=False
        ))
    )

    # Cumulative number of unique destination IPs per source IP
    df["unique_dst_cum"] = (
        df.groupby("src_ip")["dst_ip"]
        .transform(lambda x: x.map(
            lambda value: value
        ).groupby(x).cumcount())
    )

    return df

def calculate_borda_score(
    df: pd.DataFrame,
    score_columns: list,
    ascending: bool = False
) -> pd.DataFrame:

    df = df.copy()

    n_features = len(df)

    # Calculate rank for each importance method
    rank_columns = []

    for col in score_columns:

        rank_col = f"{col}_rank"

        df[rank_col] = df[col].rank(
            ascending=ascending,
            method="average"
        )

        rank_columns.append(rank_col)

    # Calculate Borda score
    df["borda_score"] = sum(
        n_features - df[col] + 1
        for col in rank_columns
    )

    # Sort by aggregated score
    df = df.sort_values(
        by="borda_score",
        ascending=False
    ).reset_index(drop=True)

    # Final ranking
    df["final_rank"] = df["borda_score"].rank(
        ascending=False,
        method="min"
    ).astype(int)

    return df

def create_port_entropy_features(df: pd.DataFrame, window: str = "1H") -> pd.DataFrame:
    """Create port entropy features per src_ip over rolling window."""
    df = df.copy()
    df = df.sort_values(["src_ip", "event_timestamp"])

    def entropy(series):
        """Calculate Shannon entropy."""
        vc = series.value_counts(normalize=True)
        return -(vc * np.log2(vc)).sum()

    period = pd.Timedelta(hours=1)

    df = df.sort_values(["src_ip", "event_timestamp"]).copy()

    rolled = (
        df.groupby("src_ip")
        .rolling(
            window=period,
            on="event_timestamp",
            closed="left",
        )["port"]
        .apply(entropy, raw=True)
    )

    rolled.columns = ["src_ip", "event_timestamp", f"port_entropy_{window}"]
    df = df.merge(rolled, on=["src_ip", "event_timestamp"], how="left")

    return df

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
            "timestamp", "event_timestamp", "src_ip", "dst_ip",
            "protocol", "status", "status_clean", "label",
            "anomaly_type", "target", "anomaly_type_target",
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

    df = clean_df.copy()

    # Create features
    df = create_temporal_features(df)
    df = create_frequency_features(df)
    print("Columns after frequency features:")
    print(df.columns.tolist())

    print("Duplicate columns:")
    print(df.columns[df.columns.duplicated()].tolist())

    print("bytes_clean dtype:", df["bytes_clean"].dtype)
    df = create_rolling_features(
        df,
        groupby_col="src_ip",
        value_col="bytes_clean",
        time_col="event_timestamp"
    )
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