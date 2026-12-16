import json
from pktmodels import register


def test_verify_flags_public_card_without_redistribution_right(tmp_path):
    d = tmp_path / "models" / "S" / "r1"; d.mkdir(parents=True)
    (d / "b.pkt.zip").write_bytes(b"b"); (d / "run_spec.toml").write_text("x"); (d / "m.toml").write_text("m")
    from pktmodels.util import sha256_file
    card = {"bundle": {"file": "b.pkt.zip", "sha256": sha256_file(d / "b.pkt.zip"), "warnings": []},
            "run_spec_sha256": sha256_file(d / "run_spec.toml"), "mechanism": {"file": "m.toml", "sha256": sha256_file(d / "m.toml")},
            "visibility": "public", "licence": {"license": "AAAS-exclusive", "redistribute_data": False},
            "study_key": "S", "run_id": "r1", "data_ref": {}}
    (d / "RUN_CARD.json").write_text(json.dumps(card))
    register.update_index(tmp_path)
    errs = register.verify(tmp_path)
    assert any("marked public" in e for e in errs)
