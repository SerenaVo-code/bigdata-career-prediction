import json

import pandas as pd

from career_map.common.text import doc_pham_vi
from career_map.labeling.annotations import bang_dai, cohen_kappa, dong_thuan


def _ghi(path, who, levels_by_id):
    recs = {i: dict(state="done", levels=lv, proof={}, empty=not lv) for i, lv in levels_by_id.items()}
    path.write_text(json.dumps(dict(version="test", who=who, records=recs), ensure_ascii=False), encoding="utf-8")
    return str(path)


def test_cohen_kappa_vi_du_tay():
    a = [1] * 20 + [1] * 5 + [0] * 3 + [0] * 22
    b = [1] * 20 + [0] * 5 + [1] * 3 + [0] * 22
    po, k = cohen_kappa(a, b)
    assert round(po, 2) == 0.84 and round(k, 2) == 0.68


def test_bang_dai_va_dong_thuan(tmp_path):
    codes, _, _ = doc_pham_vi()
    ma = codes["CNTT"][:3]
    f1 = _ghi(tmp_path / "a.json", "A", {"1": {ma[0]: 1, ma[1]: 2}, "2": {}})
    f2 = _ghi(tmp_path / "b.json", "B", {"1": {ma[0]: 1}, "2": {ma[2]: 1}})
    b, tin = bang_dai(f1)
    assert set(tin.id) == {"1", "2"} and b.nhan.sum() == 2
    pd.DataFrame(dict(id=["1", "2"], job=["CNTT", "CNTT"])).to_csv(tmp_path / "tin.csv", index=False)
    tom = dong_thuan(f1, f2, str(tmp_path / "tin.csv"), str(tmp_path / "out"))
    assert tom["so_cap"] == 2 * len(codes["CNTT"]) and tom["so_bat_dong"] == 2


def test_kappa_bootstrap_chua_diem_uoc_luong():
    from career_map.labeling.annotations import kappa_bootstrap
    idx = pd.MultiIndex.from_tuples([(str(i // 4), f"K{i % 4}") for i in range(80)], names=["id", "ma"])
    a = pd.Series([i % 3 == 0 for i in range(80)], index=idx).astype(int)
    b = a.copy(); b.iloc[::10] = 1 - b.iloc[::10]
    k = cohen_kappa(a, b)[1]
    lo, hi = kappa_bootstrap(a, b, so_lan=500)
    assert lo <= k <= hi
