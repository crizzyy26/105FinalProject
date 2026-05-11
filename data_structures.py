"""
QuickServe Medical Clinic - Core Data Structures & Algorithms
Custom implementations (no external algorithm libraries):
  - Queue (FIFO) for normal patient flow
  - Binary Heap Tree (Priority Queue) for urgent patients
  - Merge Sort for appointment scheduling
"""

# ── 1. FIFO Queue ──────────────────────────────────────────────────────────────

class PatientQueue:
    """Standard FIFO queue for walk-in patients.  O(1) enqueue/dequeue."""

    def __init__(self):
        self._items: list = []

    def enqueue(self, patient: dict) -> None:
        self._items.append(patient)

    def dequeue(self) -> dict | None:
        if self.is_empty():
            return None
        return self._items.pop(0)

    def peek(self) -> dict | None:
        return self._items[0] if self._items else None

    def is_empty(self) -> bool:
        return len(self._items) == 0

    def size(self) -> int:
        return len(self._items)

    def all_patients(self) -> list:
        return list(self._items)


# ── 2. Binary Heap (Max-Heap) Priority Queue ───────────────────────────────────

class PriorityQueue:
    """
    Binary Heap-based Priority Queue for urgent patients.
    Higher urgency_level = higher priority.
    O(log n) insert / extract-max.
    """

    def __init__(self):
        self._heap: list = []          # Each item: dict with urgency_level key

    # ---- Heap helpers ----
    def _parent(self, i): return (i - 1) // 2
    def _left(self, i):   return 2 * i + 1
    def _right(self, i):  return 2 * i + 2

    def _swap(self, i, j):
        self._heap[i], self._heap[j] = self._heap[j], self._heap[i]

    def _heapify_up(self, i):
        while i > 0:
            p = self._parent(i)
            if self._heap[i]["urgency_level"] > self._heap[p]["urgency_level"]:
                self._swap(i, p)
                i = p
            else:
                break

    def _heapify_down(self, i):
        n = len(self._heap)
        while True:
            largest = i
            l, r = self._left(i), self._right(i)
            if l < n and self._heap[l]["urgency_level"] > self._heap[largest]["urgency_level"]:
                largest = l
            if r < n and self._heap[r]["urgency_level"] > self._heap[largest]["urgency_level"]:
                largest = r
            if largest != i:
                self._swap(i, largest)
                i = largest
            else:
                break

    # ---- Public API ----
    def insert(self, patient: dict) -> None:
        self._heap.append(patient)
        self._heapify_up(len(self._heap) - 1)

    def extract_max(self) -> dict | None:
        if self.is_empty():
            return None
        if len(self._heap) == 1:
            return self._heap.pop()
        root = self._heap[0]
        self._heap[0] = self._heap.pop()
        self._heapify_down(0)
        return root

    def peek(self) -> dict | None:
        return self._heap[0] if self._heap else None

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def size(self) -> int:
        return len(self._heap)

    def all_patients(self) -> list:
        """Return a sorted view (highest priority first) without mutating the heap."""
        return sorted(self._heap, key=lambda p: p["urgency_level"], reverse=True)


# ── 3. Merge Sort ──────────────────────────────────────────────────────────────

def merge_sort(appointments: list, key: str = "appointment_time") -> list:
    """
    Stable O(n log n) Merge Sort.
    Sorts a list of appointment dicts by the given key (default: datetime string).
    """
    if len(appointments) <= 1:
        return appointments

    mid = len(appointments) // 2
    left  = merge_sort(appointments[:mid],  key)
    right = merge_sort(appointments[mid:],  key)
    return _merge(left, right, key)


def _merge(left: list, right: list, key: str) -> list:
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][key] <= right[j][key]:
            result.append(left[i]); i += 1
        else:
            result.append(right[j]); j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result
