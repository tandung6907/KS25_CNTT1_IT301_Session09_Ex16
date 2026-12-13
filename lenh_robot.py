"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""

import sys


_INVALID_MESSAGE = "Chuỗi lệnh không hợp lệ"
_PREVIEW_LENGTH = 12


# ĐÃ SỬA: thay các phần chưa triển khai bằng bộ giải mã lặp, không dùng đệ quy.
def decode_v1(commands):
    """Giải mã bằng ngăn xếp; O(n + S) thời gian, O(n + m) bộ nhớ."""
    if not isinstance(commands, str):
        raise ValueError(_INVALID_MESSAGE)

    frames = []
    current_parts = []
    index = 0

    while index < len(commands):
        char = commands[index]
        if char in "LRUD":
            current_parts.append(char)
            index += 1
        elif char.isdigit() and char.isascii():
            end = index
            while end < len(commands) and commands[end].isdigit() and commands[end].isascii():
                end += 1
            try:
                repeat = int(commands[index:end])
            except ValueError:
                raise ValueError(_INVALID_MESSAGE) from None
            if repeat < 1 or end == len(commands) or commands[end] != "[":
                raise ValueError(_INVALID_MESSAGE)
            frames.append((repeat, current_parts))
            current_parts = []
            index = end + 1
        elif char == "]":
            if not frames:
                raise ValueError(_INVALID_MESSAGE)
            repeat, parent_parts = frames.pop()
            parent_parts.append("".join(current_parts) * repeat)
            current_parts = parent_parts
            index += 1
        else:
            raise ValueError(_INVALID_MESSAGE)

    if frames:
        raise ValueError(_INVALID_MESSAGE)
    return "".join(current_parts)


def _parse_commands(commands):
    """Phân tích chuỗi thành các danh sách lệnh lồng nhau, không dùng đệ quy."""
    if not isinstance(commands, str):
        raise ValueError(_INVALID_MESSAGE)

    root = []
    current = root
    frames = []
    index = 0

    while index < len(commands):
        char = commands[index]
        if char in "LRUD":
            current.append(char)
            index += 1
        elif char.isdigit() and char.isascii():
            end = index
            while end < len(commands) and commands[end].isdigit() and commands[end].isascii():
                end += 1
            try:
                repeat = int(commands[index:end])
            except ValueError:
                raise ValueError(_INVALID_MESSAGE) from None
            if repeat < 1 or end == len(commands) or commands[end] != "[":
                raise ValueError(_INVALID_MESSAGE)
            frames.append((repeat, current))
            current = []
            index = end + 1
        elif char == "]":
            if not frames:
                raise ValueError(_INVALID_MESSAGE)
            repeat, parent = frames.pop()
            parent.append((repeat, current))
            current = parent
            index += 1
        else:
            raise ValueError(_INVALID_MESSAGE)

    if frames:
        raise ValueError(_INVALID_MESSAGE)
    return root


def _sequences_in_postorder(root):
    """Trả các danh sách con trước danh sách cha bằng duyệt lặp."""
    ordered = []
    pending = [root]
    while pending:
        sequence = pending.pop()
        ordered.append(sequence)
        for item in sequence:
            if isinstance(item, tuple):
                pending.append(item[1])
    return reversed(ordered)


def decode_v2(commands):
    """Tạo AST rồi dựng kết quả; O(n + S) thời gian, O(n + m) bộ nhớ."""
    root = _parse_commands(commands)
    decoded = {}
    for sequence in _sequences_in_postorder(root):
        parts = []
        for item in sequence:
            if isinstance(item, str):
                parts.append(item)
            else:
                repeat, child = item
                parts.append(decoded.pop(id(child)) * repeat)
        decoded[id(sequence)] = "".join(parts)
    return decoded[id(root)]


def _summarize_commands(commands):
    """Dùng cùng cấu trúc của giải pháp 2, chỉ giữ độ dài và 12 ký tự đầu."""
    root = _parse_commands(commands)
    summaries = {}
    for sequence in _sequences_in_postorder(root):
        total_length = 0
        prefix = ""
        for item in sequence:
            if isinstance(item, str):
                item_length = 1
                item_prefix = item
            else:
                repeat, child = item
                child_length, child_prefix = summaries[id(child)]
                item_length = child_length * repeat
                if child_length and len(prefix) < _PREVIEW_LENGTH:
                    needed = _PREVIEW_LENGTH - len(prefix)
                    copies = (needed + len(child_prefix) - 1) // len(child_prefix)
                    item_prefix = (child_prefix * min(repeat, copies))[:needed]
                else:
                    item_prefix = ""
            total_length += item_length
            if len(prefix) < _PREVIEW_LENGTH:
                prefix += item_prefix[:_PREVIEW_LENGTH - len(prefix)]
        summaries[id(sequence)] = (total_length, prefix)
    return summaries[id(root)]


def route_message(commands):
    """Dùng bộ phân tích lặp và tóm tắt đầu ra; O(n) thời gian và bộ nhớ."""
    try:
        length, prefix = _summarize_commands(commands)
    except ValueError:
        return f"Từ chối: {_INVALID_MESSAGE}"

    preview = prefix if length <= _PREVIEW_LENGTH else prefix + "..."
    return f"{length} bước: {preview}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))
