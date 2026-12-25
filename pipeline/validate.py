from pathlib import Path
import pandas as pd
import pandera.pandas as pa
def parse_dates(s):
    out = pd.Series(pd.NaT, index=s.index)       
    for f in ["%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%b-%y"]:
        out = out.fillna(pd.to_datetime(s, format=f, errors="coerce"))
    return out
RULES = {
    "UNIT": lambda s: s.isin(["Kg", "Boxes", "Crates"]), 
    "QTY": lambda s: pd.to_numeric(s, errors="coerce").gt(0),
    "RATE": lambda s: pd.to_numeric(s, errors="coerce").gt(0),
    "AMOUNT": lambda s: pd.to_numeric(s, errors="coerce").gt(0),
    "TXN_DATE": lambda s: parse_dates(s).between("2025-12-01", "2026-11-30"),
    "PAY_DATE": lambda s: s.isna() | parse_dates(s).notna(),
        "TYPE": lambda s: s.isin(["Patti", "Sale", "Agent patti", "Collection", "Purchase"]),
    "VARIETY": lambda s: s.isin(["Royal Delicious", "Royal", "RD", "Delicious",
                                 "Royal Gala", "Gala", "Galla", "RG", "Red Gold",
                                 "Golden", "Granny Smith", "Granny", "GS"]),
    "GRADE": lambda s: s.isin(["Extra Large", "EL", "XL", "Large", "L", "Medium", "M",
                               "Small", "S", "Extra Small", "ES", "Pittu", "Pitto"]),
    "MARKET": lambda s: s.isna() | s.isin(["Azadpur", "Delhi Azadpur", "Parala",
                                           "Bhattakufar", "Shimla (Bhattakufar)",
                                           "Chandigarh", "CA store", "Society shed"]),
    "TXN_NO": lambda s: s.notna(),
    "PARTY_CODE": lambda s: s.notna(),
    "PARTY_NAME": lambda s: s.notna(),
    "MOBILE": lambda s: s.isna() | s.str.fullmatch(r"\d{10}", na=False),
    "VILLAGE": lambda s: s.isna() | s.str.strip().ne(""),
    "REMARKS": lambda s: s.isna() | s.isin(["labour 25/box", "commission 6%", "freight 120/box",
                                           "hail marks", "scab"]),
    "FREIGHT": lambda s: s.isna() | s.isin(["110/box", "120", "2.5/kg"]),
    "COMMISSION": lambda s: s.isna() | s.isin(["5%", "6%", "6"]),
}

WARN_ONLY = {"PARTY_CODE"}   # count chesthundi, run aapadu

def validate(df, name="data"):
    stop = []
    for col, rule in RULES.items():
        schema = pa.DataFrameSchema({col: pa.Column(checks=pa.Check(rule, ignore_na=False), nullable=True)})
        try:
            schema.validate(df, lazy=True)
            n = 0
        except pa.errors.SchemaErrors as e:
            n = len(e.failure_cases)
        print(col, "failed rows:", n)
        if n and col not in WARN_ONLY:
            stop.append(col)
    if stop:
        raise SystemExit(f"{name}: checks failed for {stop}. Run stopped.")

if __name__ == "__main__":
    for path in sorted(Path("data/raw").rglob("*.csv")):
        print("\n", path.name)
        validate(pd.read_csv(path, dtype=str))
    
    files = sorted(Path("data/raw").rglob("*.csv"))
    df = pd.concat([pd.read_csv(p, dtype=str).assign(file=p.name, row=lambda d: d.index + 2)
                    for p in files], ignore_index=True)

    data_cols = df.columns.drop(["file", "row"])
    dup = df.duplicated(subset=data_cols, keep="first")     # modati copy unchu
    test = df["PARTY_NAME"].str.contains(r"test|dummy|sample|trial", case=False, na=False)

    df["reason"] = ""
    df.loc[dup, "reason"] += "exact duplicate; "
    df.loc[test, "reason"] += "test row; "

    out = df[dup | test].drop(columns=["PARTY_NAME", "MOBILE", "VILLAGE"])
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    out.to_csv("data/processed/set_aside.csv", index=False)

    print("\nduplicates:", dup.sum(), "| test rows:", test.sum(), "| set aside:", len(out))