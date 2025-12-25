# 📝 Motionz Reviewer (Full Local Processing)

**Sequential Audit Trail & Multi-Level Document Integrity System**

Motionz Reviewer is a security-focused PDF management tool designed to ensure documents follow a strict chain of command. By utilizing SHA-256 digital fingerprinting and hardware accountability tracking, it creates an immutable audit trail embedded directly within the document metadata.

---

## ✨ Key Features

* **Sequential Tiered Approval:** Enforces a linear workflow (Level 0 → Level 1 → Level 2 → Level 3). A document cannot be signed by a reviewer until it has been initialized by a Creator.
* **Cryptographic Integrity:** Every action generates a unique **SHA-256 hash** of the file. If the file is tampered with between approval stages, the audit trail will reflect the discrepancy.
* **Hardware Accountability:** Automatically logs the **Computer Name** and **OS Version** for every signature, ensuring a forensic link between the digital signature and the physical machine.
* **Embedded Metadata Audit:** Stores the entire history within the PDF’s internal metadata, making the audit trail portable and accessible without a database.

---

## 🚀 How It Works

1. **Initialize (Level 0):** A creator loads a raw PDF and sets their name/position. The system "births" the record and injects the first unique hash.
2. **Sequential Review (Level 1, 2, 3, etc):** Reviewers sign the document in order. The system verifies that the previous level exists before allowing a new signature.
3. **Audit View:** The "Document Logs" section provides a real-time console view of the hidden metadata, showing exactly who signed what, when, and on which machine.

---

## 🛠️ Installation & Setup

### Prerequisites

* Python 3.8+
* `pip` (Python package manager)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/hanifabd/motionz-reviewer.git
cd motionz-reviewer

```


2. Install dependencies:
```bash
pip install -r requirements.txt

```


3. Run the application:
```bash
python main.py

```



---

## 📦 Building the Executable

To bundle the application into a standalone Windows `.exe` using Git Bash:

```bash
pyinstaller --noconfirm --onedir --windowed \
--icon "assets/icons/motionz.ico" \
--add-data "assets;assets" \
--name "MotionzReviewer" \
"main.py"
```

---

### Preview

![Motionz Reviewer preview](assets/misc/1.jpeg)

---

![Motionz Reviewer preview](assets/misc/2.jpeg)

---

![Motionz Reviewer preview](assets/misc/3.jpeg)
