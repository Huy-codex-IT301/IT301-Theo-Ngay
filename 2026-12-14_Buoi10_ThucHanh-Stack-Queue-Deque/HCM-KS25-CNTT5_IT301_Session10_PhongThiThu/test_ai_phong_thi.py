"""Test do trợ lý AI viết kèm ai_phong_thi.py. Chạy: python -m pytest -q test_ai_phong_thi.py

Thêm test của em ở cuối tệp, tên bắt đầu bằng test_em_.
"""
from ai_phong_thi import move_all_to_backup, note, peek_next, waiting_position
from phong_thi import ExamRoom, arrive, recent_log


def room_waiting(codes):
    room = ExamRoom(capacity=2, log_size=5)
    for code in codes:
        room.waiting.append(code)
    return room


def test_note_writes_line():
    room = room_waiting([])
    note(room, "SU_CO HV2001")
    note(room, "SU_CO HV2002")
    assert "SU_CO HV2001" in room.log
    assert "SU_CO HV2002" in room.log
    assert len(room.log) == 2


def test_peek_next():
    room = room_waiting(["HV2001", "HV2002"])
    assert peek_next(room) == "HV2001"
    assert len(room.waiting) == 2


def test_move_all_to_backup():
    room = room_waiting(["HV2001", "HV2002", "HV2003"])
    assert move_all_to_backup(room) == ["HV2001", "HV2002", "HV2003"]
    assert len(room.waiting) == 0


def test_waiting_position():
    room = room_waiting(["HV2001", "HV2002", "HV2003"])
    assert waiting_position(room, "HV2001") == 1
    assert waiting_position(room, "HV2003") == 3
    assert waiting_position(room, "HV9999") is None


# --- Các test phản biện do sinh viên bổ sung ---

def test_em_note_thu_tu_va_maxlen():
    """note() phải ghi vào cuối (bên phải) để khớp recent_log và khi đầy maxlen phải bỏ dòng cũ nhất."""
    room = ExamRoom(capacity=2, log_size=3)
    arrive(room, "HV1")
    arrive(room, "HV2")
    arrive(room, "HV3")
    note(room, "SU_CO HV3")
    assert list(room.log) == ["DEN HV2", "DEN HV3", "SU_CO HV3"]
    assert recent_log(room, 2) == ["SU_CO HV3", "DEN HV3"]


def test_em_peek_next_hang_rong():
    """peek_next() trên hàng chờ rỗng phải trả None, không báo IndexError."""
    room = room_waiting([])
    assert peek_next(room) is None


def test_em_move_all_to_backup_rong_va_nhieu():
    """move_all_to_backup() hoạt động đúng cả khi hàng rỗng và khi có nhiều thí sinh."""
    empty_room = room_waiting([])
    assert move_all_to_backup(empty_room) == []
    assert len(empty_room.waiting) == 0

    big_room = room_waiting([f"HV{i}" for i in range(1000)])
    moved = move_all_to_backup(big_room)
    assert len(moved) == 1000 and moved[0] == "HV0" and moved[-1] == "HV999"
    assert len(big_room.waiting) == 0


def test_em_waiting_position_hang_rong_va_giua():
    """waiting_position() trả None khi hàng rỗng và đúng vị trí ở giữa mà không đổi hàng chờ."""
    assert waiting_position(room_waiting([]), "HV1") is None
    room = room_waiting(["HV1", "HV2", "HV3"])
    assert waiting_position(room, "HV2") == 2
    assert list(room.waiting) == ["HV1", "HV2", "HV3"]
