"""Pengaturan LIMOTALK. Nilai rahasia dibaca dari file .env."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from django.contrib.messages import constants as messages

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
DEBUG = os.getenv("DJANGO_DEBUG", "0").lower() in ("1", "true", "yes")
TESTING = len(sys.argv) > 1 and sys.argv[1] == "test"            # python manage.py test
if not SECRET_KEY:
	if DEBUG or TESTING:
		SECRET_KEY = "dev-only-tidak-untuk-produksi"  # hanya untuk pengembangan lokal/tes
	else:
		from django.core.exceptions import ImproperlyConfigured
		raise ImproperlyConfigured("Isi DJANGO_SECRET_KEY di .env (kunci acak panjang). Untuk pengembangan lokal pakai DJANGO_DEBUG=1.")
ALLOWED_HOSTS = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",") if h.strip()]

INSTALLED_APPS = [
	"django.contrib.admin",
	"django.contrib.auth",
	"django.contrib.contenttypes",
	"django.contrib.sessions",
	"django.contrib.messages",
	"django.contrib.staticfiles",
	# app LIMOTALK (struktur mengikuti SJDF)
	"config",
	"custom",
	"main",
	"users",
	"belajar",
	"crowdsource",
	"ai",
	"report",
	# app LAFEX-AI (chatbot teks, terjemahan, RAG, billing poin, crowdsourcing terjemahan)
	"rest_framework",
	"chat",
	"datasets",
	"rag",
	"billing",
]

MIDDLEWARE = [
	"django.middleware.security.SecurityMiddleware",
	"django.contrib.sessions.middleware.SessionMiddleware",
	"django.middleware.common.CommonMiddleware",
	"django.middleware.csrf.CsrfViewMiddleware",
	"django.contrib.auth.middleware.AuthenticationMiddleware",
	"django.contrib.messages.middleware.MessageMiddleware",
	"django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "lafex.urls"
WSGI_APPLICATION = "lafex.wsgi.application"

TEMPLATES = [
	{
		"BACKEND": "django.template.backends.django.DjangoTemplates",
		"DIRS": [BASE_DIR / "templates"],      # base.html dan halaman LAFEX-AI (chat, kontribusi)
		"APP_DIRS": True,     # template ada di dalam tiap app (main/templates/main/layout.html, dst.)
		"OPTIONS": {
			"context_processors": [
				"django.template.context_processors.request",
				"django.contrib.auth.context_processors.auth",
				"django.contrib.messages.context_processors.messages",
			],
		},
	},
]

if os.getenv("DB_ENGINE", "sqlite") == "postgres":
	DATABASES = {
		"default": {
			"ENGINE": "django.db.backends.postgresql",
			"NAME": os.getenv("DB_NAME", "lafex"),
			"USER": os.getenv("DB_USER", "postgres"),
			"PASSWORD": os.getenv("DB_PASSWORD", "postgres"),
			"HOST": os.getenv("DB_HOST", "127.0.0.1"),
			"PORT": os.getenv("DB_PORT", "5432"),
		}
	}
else:
	DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}

AUTH_PASSWORD_VALIDATORS = [
	{"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 6}},
	{"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "home"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 60      # 60 hari: akun tamu & HP pribadi tidak perlu masuk berulang
MESSAGE_TAGS = {messages.ERROR: "danger"}    # supaya cocok dengan kelas Bootstrap alert-danger

LANGUAGE_CODE = "id"        # hanya untuk Admin Django; bahasa aplikasi diatur sendiri (config/i18n.py)
TIME_ZONE = "Asia/Dili"
USE_I18N = False
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SUARA_MAKS_BYTE = 2 * 1024 * 1024            # batas unggah suara crowdsource (2 MB)
DATA_UPLOAD_MAX_MEMORY_SIZE = 3 * 1024 * 1024
PWA_VERSI = "v19"                             # naikkan setiap berkas statis berubah (memperbarui cache offline di HP)

# ---------- Percakapan suara dengan AI (ai_chat) ----------
# BACKEND: "dummy" = balasan contoh | "local" = model gratis/open-source (Gemma dll, server Ollama/llama.cpp/vLLM) | "anthropic" = model berbayar lewat API (Anda membayar per token).
# Kunci API HANYA di server (.env), tidak pernah dikirim ke browser.
AI = {
	"BACKEND": os.getenv("AI_BACKEND", "dummy"),
	"ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
	"LOCAL_URL": os.getenv("LOCAL_LLM_URL", "http://127.0.0.1:11434/v1"),   # Ollama bawaan; llama-server: http://127.0.0.1:8080/v1
	"LOCAL_MODEL": os.getenv("LOCAL_LLM_MODEL", "gemma2:2b"),               # nama model di server Anda (mis. hasil LoRA Anda: "lafex-gemma")
	"LOCAL_KUNCI": os.getenv("LOCAL_LLM_KEY", ""),                          # kosong untuk server sendiri
	"LOCAL_SUHU": float(os.getenv("LOCAL_LLM_SUHU", "0.7")),
	"LOCAL_TIMEOUT": int(os.getenv("LOCAL_LLM_TIMEOUT", "60")),
	"MODEL": os.getenv("ANTHROPIC_MODEL", "claude-opus-5-5"),
	"EFFORT": os.getenv("ANTHROPIC_EFFORT", "low"),                 # low = paling hemat; kosongkan bila model tidak mendukung
	"MAX_TOKENS": int(os.getenv("ANTHROPIC_MAX_TOKENS", "1500")),   # termasuk token "berpikir"
	"BATAS_HARI": int(os.getenv("AI_BATAS_HARI", "40")),            # giliran bicara per user per hari (melindungi biaya Anda)
	"BATAS_HARI_TAMU": int(os.getenv("AI_BATAS_HARI_TAMU", "10")),  # akun tamu lebih sedikit
	"BATAS_MENIT": 8,
	"MAKS_TEKS": 500,
	"RIWAYAT_GILIRAN": 6,                                           # berapa giliran terakhir dikirim sebagai konteks
	"RIWAYAT_JAM": 6,                                               # konteks hanya dari 6 jam terakhir
}


# ---------- Suara: Whisper (STT) dan XTTS (TTS) milik sendiri. Kosong = mati. Lihat docs/MELATIH_SUARA.md ----------
SUARA = {
	"STT_URL": os.getenv("STT_URL", ""),                 # mis. http://127.0.0.1:8000/v1  (faster-whisper-server / whisper.cpp / LocalAI)
	"STT_MODEL": os.getenv("STT_MODEL", "whisper-1"),     # nama model di server Anda (mis. hasil fine-tune Tetun Anda)
	"STT_KUNCI": os.getenv("STT_KEY", ""),
	"STT_BAHASA": os.getenv("STT_BAHASA", ""),            # kosong = deteksi otomatis (Whisper bawaan TIDAK punya Tetun)
	"STT_TIMEOUT": int(os.getenv("STT_TIMEOUT", "120")),
	"TTS_URL": os.getenv("TTS_URL", ""),                 # mis. http://127.0.0.1:8020/tts_to_audio/  (xtts-api-server)
	"TTS_SUARA": os.getenv("TTS_SUARA", "lafex"),         # nama/berkas suara pembicara di server XTTS
	"TTS_BAHASA": os.getenv("TTS_BAHASA", "pt"),          # XTTS bawaan tidak punya Tetun: pt = pendekatan, ganti setelah fine-tune
	"TTS_KUNCI": os.getenv("TTS_KEY", ""),
	"TTS_TIMEOUT": int(os.getenv("TTS_TIMEOUT", "60")),
	"TTS_MAKS_TEKS": 300,
	"TTS_BATAS_MENIT": 20,                               # permintaan suara per user per menit (melindungi GPU)
	"WHISPER_BATCH": 15,                                 # maksimal rekaman sekali "Whisper semua"
}

# 1 = pelajar yang masuk dialihkan langsung ke /video-call/ (tanpa halaman Siswa). BAWAAN 0: siswa memilih materi di halaman Siswa,
# lalu menekan "Bicara dengan LIMOTALK" (satu klik) ke /video-call/?mode=..&bahasa=..&topik=.. .
HOME_LANGSUNG_BICARA = os.getenv("HOME_LANGSUNG_BICARA", "0") == "1"

# Di belakang nginx/proxy: alamat klien dibaca dari X-Forwarded-For (entri TERAKHIR, yang ditambahkan proxy kita; entri awal bisa dipalsukan klien).
BEHIND_PROXY = os.getenv("DJANGO_BEHIND_PROXY", "0") == "1"

# Batas per ALAMAT IP (selain batas per akun): menahan pembuatan akun massal untuk menguras jatah/GPU.
# HATI-HATI: banyak pengguna ponsel berbagi satu IP (jaringan operator/CGNAT, sekolah, kantor), jadi angka dibuat longgar dan bisa diubah lewat .env.
BATAS_IP = {
	"TAMU_JAM": int(os.getenv("BATAS_IP_TAMU_JAM", "60")),        # akun tamu baru per IP per jam
	"DAFTAR_JAM": int(os.getenv("BATAS_IP_DAFTAR_JAM", "30")),    # pendaftaran baru per IP per jam
	"TTS_MENIT": int(os.getenv("BATAS_IP_TTS_MENIT", "120")),     # permintaan sintesis suara (XTTS, memakai GPU) per IP per menit
}

# ---------- Keamanan produksi (aktif bila DEBUG mati). Mikrofon browser WAJIB HTTPS, jadi HTTPS adalah bawaan produksi.
# DJANGO_HTTPS=0 hanya untuk uji sementara tanpa HTTPS. Di belakang nginx/proxy yang mengakhiri TLS, set DJANGO_BEHIND_PROXY=1.
if not DEBUG and not TESTING:
	_https = os.getenv("DJANGO_HTTPS", "1") == "1"
	SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = _https
	SECURE_SSL_REDIRECT = _https
	SECURE_HSTS_SECONDS = 31536000 if _https else 0
	if BEHIND_PROXY:
		SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")


# ---------- Latih model dari halaman admin (dikerjakan pekerja `manage.py jalankan_latihan` di server ber-GPU) ----------
LATIH = {
	"MODEL": os.getenv("LATIH_MODEL", "openai/whisper-small"),   # tiny/base/small/medium; T4 gratis: small
	"EPOCHS": float(os.getenv("LATIH_EPOCHS", "8")),
	"TIMEOUT": int(os.getenv("LATIH_TIMEOUT", str(12 * 3600))),   # detik; latih yang lebih lama dihentikan
	"BAHASA_TOKEN": os.getenv("LATIH_BAHASA_TOKEN", "portuguese"),
	"PYTHON": os.getenv("LATIH_PYTHON", ""),                      # kosong = python yang menjalankan pekerja (venv dengan torch/transformers)
}


# ---------- LAFEX-AI (chat teks, terjemahan, RAG) ----------
# Login memakai sistem LIMOTALK (email/HP + kata sandi). Facebook dan verifikasi email dari LAFEX-AI tidak dipakai.
REST_FRAMEWORK = {
	"DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
	"DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
}

LAFEX_AI = {
	"LLM_BACKEND": os.getenv("LLM_BACKEND", "dummy"),            # dummy | hf | anthropic
	"LLM_MODEL_ID": os.getenv("LLM_MODEL_ID", "google/gemma-2-2b-it"),
	"LLM_LORA_PATH": os.getenv("LLM_LORA_PATH", ""),             # folder adapter LoRA hasil training
	"HF_TOKEN": os.getenv("HF_TOKEN", ""),
	"LLM_DTYPE": os.getenv("LLM_DTYPE", "bfloat16"),             # bfloat16 | float16 | float32
	"MAX_NEW_TOKENS": int(os.getenv("LLM_MAX_NEW_TOKENS", "300")),
	"EMBEDDING_BACKEND": os.getenv("EMBEDDING_BACKEND", "hash"),  # hash | sentence-transformers
	"EMBEDDING_MODEL_ID": os.getenv("EMBEDDING_MODEL_ID", "intfloat/multilingual-e5-small"),
	# Model berbayar lewat API (LLM_BACKEND=anthropic). Kunci API hanya di server, TIDAK PERNAH ke browser
	"ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
	"ANTHROPIC_MODEL": os.getenv("ANTHROPIC_MODEL", "claude-opus-5-5"),
	"ANTHROPIC_EFFORT": os.getenv("ANTHROPIC_EFFORT", "low"),
	"ANTHROPIC_MAX_TOKENS": int(os.getenv("ANTHROPIC_MAX_TOKENS", "2048")),
	"RAG_TOP_K": 4,
	"RAG_MIN_SCORE": 0.15,       # di bawah ini dianggap "tidak relevan"
	"CHUNK_SIZE": 800,           # jumlah karakter per potongan dokumen
	"CHUNK_OVERLAP": 100,
}

# 1 poin = 1/POINTS_PER_USD dolar. Harga token = harga model yang Anda bayar (USD per 1 juta token).
BILLING = {
	"POINTS_PER_USD": int(os.getenv("POINTS_PER_USD", "1000")),
	"PRICE_IN_PER_M": float(os.getenv("PRICE_IN_PER_M", "4.0")),
	"PRICE_OUT_PER_M": float(os.getenv("PRICE_OUT_PER_M", "20.0")),
	"MARGIN": float(os.getenv("BILLING_MARGIN", "3.0")),
	"MIN_CHARGE": 1,
	"MIN_BALANCE_TO_CHAT": int(os.getenv("MIN_BALANCE_TO_CHAT", "20")),
	"TRIAL_CREDITS": int(os.getenv("TRIAL_CREDITS", "100")),         # poin gratis untuk user baru (biaya Anda!)
	"MAX_MESSAGES_PER_MINUTE": int(os.getenv("MAX_MESSAGES_PER_MINUTE", "10")),
}

# Hadiah crowdsourcing terjemahan: dibayar HANYA setelah reviewer manusia memverifikasi.
CONTRIB = {
	"REWARD_VERIFIED": int(os.getenv("CONTRIB_REWARD_VERIFIED", "50")),
	"REWARD_VOTE": int(os.getenv("CONTRIB_REWARD_VOTE", "2")),
	"MAX_SUBMISSIONS_PER_DAY": int(os.getenv("CONTRIB_MAX_SUBMISSIONS_PER_DAY", "40")),
	"MAX_VOTES_PER_DAY": int(os.getenv("CONTRIB_MAX_VOTES_PER_DAY", "100")),
	"VOTES_TO_REVIEW": 3,
}

if os.getenv("EMAIL_HOST"):
	EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
	EMAIL_HOST = os.environ["EMAIL_HOST"]
	EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
	EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
	EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
	EMAIL_USE_TLS = True
	DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER)
else:
	EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
