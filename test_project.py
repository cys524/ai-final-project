import pytest

from config import DOMAINS
from main import 읽기, 정제


소비기록_설정 = DOMAINS["소비기록"]


def 소비행(금액):
    return {"날짜": "2026-03-15", "분류": "쇼핑", "금액": 금액}


def test_정상_금액은_그대로_남는다():
    남김, 버림 = 정제([소비행("12000")], 소비기록_설정)

    assert 남김 == [("2026-03-15", "쇼핑", 12000)]
    assert sum(버림.values()) == 0


def test_빈_금액은_제외한다():
    남김, 버림 = 정제([소비행("")], 소비기록_설정)

    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_없는_파일은_읽기_오류가_난다(tmp_path):
    없는_파일 = tmp_path / "없는파일.csv"

    with pytest.raises(FileNotFoundError):
        읽기(없는_파일)


@pytest.mark.parametrize(
    "금액, 포함",
    [("499999", True), ("500000", True), ("500001", False)],
)
def test_최댓값은_포함하고_초과하면_제외한다(금액, 포함):
    남김, 버림 = 정제([소비행(금액)], 소비기록_설정)

    if 포함:
        assert 남김 == [("2026-03-15", "쇼핑", int(금액))]
        assert 버림["범위 밖"] == 0
    else:
        assert 남김 == []
        assert 버림["범위 밖"] == 1


def test_소비기록의_음수는_환불로_남는다():
    남김, 버림 = 정제([소비행("-73171")], 소비기록_설정)

    assert 남김 == [("2026-03-15", "쇼핑", -73171)]
    assert 버림["범위 밖"] == 0