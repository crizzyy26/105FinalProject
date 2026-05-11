# QuickServe Medical Clinic
## Smart Appointment Booking System

**Proponents:** Kisha Carl D. Tan | Jhay Cris Anino — BSIT

---

## 📁 Project Files

```
quickserve/
├── app.py              ← Main Streamlit UI (run this)
├── data_structures.py  ← Queue, Binary Heap, Merge Sort (custom implementations)
├── database.py         ← SQLite persistence layer
├── requirements.txt    ← Python dependencies
└── quickserve.db       ← Auto-created on first run
```

---

## ⚙️ Setup & Run — VS Code

1. **Open the folder**
   `File → Open Folder → select the quickserve folder`

2. **Open a terminal**
   `Terminal → New Terminal`  (or Ctrl+\`)

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

5. **Open in browser**
   Streamlit will print a URL like `http://localhost:8501` — click it or paste it in your browser.

---

## ⚙️ Setup & Run — PyCharm

1. **Open the folder**
   `File → Open → select the quickserve folder`

2. **Set the Python Interpreter** *(first time only)*
   `File → Settings → Project → Python Interpreter → Add Interpreter → System / Virtualenv`

3. **Install dependencies**
   Open the terminal at the bottom: `View → Tool Windows → Terminal`
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app** — choose one method:

   **Method A — Terminal:**
   ```bash
   streamlit run app.py
   ```

   **Method B — Run Configuration:**
   - `Run → Edit Configurations → + → Python`
   - Module name: `streamlit`
   - Parameters: `run app.py`
   - Working directory: path to quickserve folder
   - Click `Run`

5. **Open in browser**
   Visit `http://localhost:8501`

---

## 🧠 Data Structures & Algorithms Used

| Feature | Data Structure | Algorithm | Complexity |
|---|---|---|---|
| Normal walk-in queue | Queue (FIFO) | FIFO Scheduling | O(1) |
| Urgent patient handling | Binary Heap Tree (Priority Queue) | Priority Scheduling | O(log n) |
| Appointment storage | List | Append | O(1) |
| Schedule display | List | Merge Sort | O(n log n) |

---

## 🖥️ Pages

- **Dashboard** — Live queue status and today's appointments
- **Book Appointment** — Schedule patients with date/time
- **Walk-in Registration** — Register walk-ins, assign queue number & urgency
- **Serve Patients** — Call next patient from FIFO or Priority queue
- **Appointments List** — All appointments sorted by Merge Sort
- **Served Log** — History of served patients
