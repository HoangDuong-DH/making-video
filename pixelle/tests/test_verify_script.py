from pathlib import Path


def test_verify_ps1_is_ascii_for_windows_powershell():
    verify_script = Path(__file__).resolve().parents[2] / "verify.ps1"
    data = verify_script.read_bytes()

    non_ascii = sorted({byte for byte in data if byte > 0x7F})

    assert non_ascii == []
