# 🔐 VaultX — Secure Password Manager

**Your digital life, secured.**

VaultX is an offline Windows password manager built with Python. It provides a desktop interface for securely managing credentials, generating strong passwords, and monitoring password health.

Designed with a modern interface and encryption-focused architecture, VaultX keeps vault data local rather than relying on cloud synchronization.

<p align="center">
  <img src="assets/vaultx_logo.png" alt="VaultX Logo" width="180">
</p>

---

## ✨ Features

### 🔒 Secure Vault
- Master-password-based vault authentication.
- AES-256-GCM authenticated encryption.
- Argon2id key derivation.
- Secure storage of encrypted password entries.
- Automatic session locking.

### 🔑 Password Management
- Add and manage saved credentials.
- Store encrypted password entries.
- Copy credentials using clipboard functionality.
- Manage your digital credentials from one desktop application.

### ⚡ Password Generator
- Generate random passwords.
- Customize password generation options.
- Create stronger passwords for different accounts.

### 🛡️ Password Health
- Analyze password strength.
- Identify potentially weak passwords.
- Review password health information.

### 📊 Dashboard & Statistics
- View vault statistics.
- Monitor your saved credentials.
- Access password health information.

### ⚙️ Preferences
- Configure automatic locking.
- Choose from supported auto-lock durations.
- Save application preferences locally.

---

## 🎨 Interface

VaultX features a modern dark interface with an electric violet and neon cyan visual theme.

| Element | Color |
|---|---|
| Background | `#0A0A1F` |
| Surface | `#16163A` |
| Primary | `#7C3AED` |
| Secondary | `#22D3EE` |
| Success | `#34D399` |

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| CustomTkinter | Desktop user interface |
| SQLite | Local database |
| SQLAlchemy | Database management |
| Cryptography | AES-256-GCM encryption |
| Argon2 | Master-password key derivation |
| Pytest | Automated testing |
| PyInstaller | Windows executable packaging |

---

## 📁 Project Structure

```text
VaultX/
│
├── assets/
│   ├── vaultx.ico
│   ├── vaultx_icon.png
│   ├── vaultx_logo.png
│   └── vaultx_splash.png
│
├── database/
│   ├── connection.py
│   └── models.py
│
├── security/
│   ├── authentication.py
│   ├── encryption.py
│   ├── key_manager.py
│   ├── password_analyzer.py
│   ├── password_generator.py
│   └── session_manager.py
│
├── services/
│   ├── preferences_service.py
│   ├── vault_health_service.py
│   ├── vault_service.py
│   └── vault_statistics.py
│
├── tests/
│
├── ui/
│   ├── app.py
│   ├── auth_page.py
│   ├── dashboard.py
│   ├── generator_page.py
│   ├── health_page.py
│   ├── passwords_page.py
│   ├── settings_page.py
│   ├── sidebar.py
│   ├── statistics_page.py
│   └── theme.py
│
├── utils/
│   └── clipboard_manager.py
│
├── config.py
├── main.py
├── requirements.txt
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites

- Windows 10 or later.
- Python installed.
- Git installed.

### 1. Clone the repository

```bash
git clone https://github.com/anannyamagesh0510/VaultX.git
```

### 2. Navigate to the project directory

```bash
cd VaultX
```

### 3. Create a virtual environment

```bash
py -m venv .venv
```

### 4. Activate the environment

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
py -m pip install -r requirements.txt
```

### 6. Run VaultX

```bash
py main.py
```

---

## 🧪 Running Tests

VaultX includes automated tests for its core functionality.

Run the test suite using:

```bash
py -m pytest
```

---

## 📦 Windows Executable

VaultX can be packaged as a standalone Windows application using PyInstaller.

The project uses an onedir distribution, containing the executable and its supporting files.

---

## 🔐 Security Notes

- VaultX is designed for offline use.
- Vault entries are encrypted using AES-256-GCM.
- Argon2id is used for master-password-based key derivation.
- The master password should be strong and kept private.
- Back up your vault data securely.
- Never share your vault database or master password.
- Do not commit personal database files, secrets, or local preferences to GitHub.

**Important:** VaultX is an educational and portfolio project. It has not undergone an independent security audit. Do not treat it as a professionally audited password manager or rely on it as the sole storage location for critical credentials.

---

## 🗺️ Future Improvements

Potential areas for future development:

- Enhanced password security insights.
- Additional vault management features.
- Improved backup and recovery workflows.
- Further UI and accessibility improvements.
- Expanded automated security testing.

---

## 👩‍💻 Author

**Anannya Magesh**

Computer Engineering Student | Developer | Technology Enthusiast

- **GitHub:** [@anannyamagesh0510](https://github.com/anannyamagesh0510)
- **LinkedIn:** [Anannya Magesh](https://www.linkedin.com/in/anannya-magesh-b9b24b30a/)

---

## 📄 License

No license has been added to this repository yet. All rights are reserved by the author unless a license is added.

---

<p align="center">
  **VaultX — Your Digital Life, Secured.** 🔐
</p>

<p align="center">
  Built with Python 
</p>
