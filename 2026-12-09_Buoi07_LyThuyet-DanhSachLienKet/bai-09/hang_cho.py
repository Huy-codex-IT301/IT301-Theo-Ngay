"""Hàng chờ phát nhạc: danh sách liên kết đơn, mỗi node giữ một chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class PlayQueue:
    def __init__(self):
        self.head = None    # bài sẽ phát tiếp theo
        self.tail = None    # bài cuối hàng chờ
        self.size = 0       # số bài đang chờ

    def add_song(self, code, title):
        """Thêm một bài vào cuối hàng chờ (không thêm nếu trùng mã). Thời gian: O(n) kiểm tra trùng + O(1) thêm cuối."""
        cleaned_code = code.strip().upper()
        cleaned_title = title.strip()

        # Kiểm tra xem mã bài đã tồn tại trong hàng chờ chưa
        current = self.head
        while current is not None:
            node_code = current.value.split(" - ", 1)[0]
            if node_code == cleaned_code:
                return f"Bài {cleaned_code} đã có trong hàng chờ."
            current = current.next

        song_text = f"{cleaned_code} - {cleaned_title}"
        node = Node(song_text)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            # Gắn nút mới vào sau tail rồi dời tail sang nút mới
            self.tail.next = node
            self.tail = node
        self.size += 1
        return f"Đã thêm: {song_text}"

    def play_next(self):
        """Lấy bài ở đầu hàng chờ ra để phát trong O(1)."""
        if self.head is None:
            return "Hàng chờ đang trống, không có bài để phát."

        song_text = self.head.value
        # Dời head sang nút kế tiếp
        self.head = self.head.next
        if self.head is None:
            # Hàng chờ vừa phát xong bài cuối cùng -> đặt tail về None
            self.tail = None
        self.size -= 1
        return f"Đang phát: {song_text}"

    def remove_song(self, code):
        """Bỏ bài có mã code khỏi hàng chờ trong O(n)."""
        cleaned_code = code.strip().upper()
        prev = None
        current = self.head

        while current is not None:
            node_code = current.value.split(" - ", 1)[0]
            if node_code == cleaned_code:
                song_text = current.value
                if prev is None:
                    # Bỏ nút đầu: dời head sang nút kế tiếp
                    self.head = current.next
                else:
                    # Bỏ nút giữa hoặc cuối: nối prev.next vượt qua current
                    prev.next = current.next

                if current is self.tail:
                    # Nếu vừa bỏ nút cuối thì cập nhật tail lùi về prev (None nếu rỗng)
                    self.tail = prev

                self.size -= 1
                return f"Đã bỏ: {song_text}"

            prev = current
            current = current.next

        return f"Không tìm thấy bài {cleaned_code} trong hàng chờ."

    def to_lines(self):
        """Trả về list các dòng hiển thị hàng chờ trong O(n)."""
        if self.head is None:
            return ["Hàng chờ đang trống."]
        lines = []
        current = self.head
        idx = 1
        while current is not None:
            lines.append(f"{idx}. {current.value}")
            current = current.next
            idx += 1
        return lines


if __name__ == "__main__":
    queue = PlayQueue()
    print(queue.add_song("ZM001", "Bình minh trên phố"))
    print(queue.add_song("  zm002 ", " Mưa đêm "))
    print(queue.add_song("ZM003", "Đường về nhà"))
    print(queue.add_song("zm001", "Bình minh trên phố"))
    print(queue.remove_song("ZM999"))
    print(queue.remove_song("zm003"))
    print(queue.add_song("ZM004", "Phố cũ"))
    for line in queue.to_lines():
        print(line)
    print("Số bài đang chờ:", queue.size)
    print(queue.play_next())
    print(queue.play_next())
    print(queue.play_next())
    print(queue.play_next())
    for line in queue.to_lines():
        print(line)
