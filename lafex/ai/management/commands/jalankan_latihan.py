"""
Pekerja untuk halaman Suara & Model. Mengambil SATU pekerjaan antre (tertua), menjalankannya, lalu mencatat hasilnya.

Jalankan di server yang punya GPU, dan biarkan berjalan:
    python manage.py jalankan_latihan            # terus memantau antrean
    python manage.py jalankan_latihan --sekali   # kerjakan yang ada lalu berhenti (untuk cron / uji)

Admin TIDAK menjalankan perintah ini; admin hanya menekan tombol di halaman. Keluaran lengkap disimpan di folder `data_suara/` dan `hasil/`.
"""
import io
import subprocess
import sys
import time
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from ai.models import JobLatihan

PINDAH_MAKS = 2000


def _ringkas(teks):
	teks = (teks or '').strip()
	return teks[-PINDAH_MAKS:] if len(teks) > PINDAH_MAKS else teks


def _ekspor(job):
	out = Path(settings.BASE_DIR) / 'data_suara' / job.bahasa
	buf = io.StringIO()
	call_command('export_suara', out=str(out), bahasa=job.bahasa, stdout=buf)
	return out, buf.getvalue()


def _latih(job):
	cfg = settings.LATIH
	data, ringkasan = _ekspor(job)                       # data selalu diekspor ulang: latih memakai rekaman terbaru yang sudah disetujui
	hasil = Path(settings.BASE_DIR) / 'hasil' / f'whisper-{job.bahasa}-{job.pk}'
	perintah = [cfg['PYTHON'] or sys.executable, 'training/finetune_whisper.py',
	            '--data', str(data / 'whisper'), '--out', str(hasil), '--model', cfg['MODEL'],
	            '--epochs', str(cfg['EPOCHS']), '--bahasa-token', cfg['BAHASA_TOKEN'], '--baseline']
	proses = subprocess.run(perintah, cwd=settings.BASE_DIR, capture_output=True, text=True, timeout=cfg['TIMEOUT'])
	keluaran = (proses.stdout or '') + (proses.stderr or '')
	if proses.returncode != 0:
		raise RuntimeError(_ringkas(keluaran) or f'skrip latih berhenti dengan kode {proses.returncode}')
	return f'{ringkasan.strip()}\nModel tersimpan di hasil/whisper-{job.bahasa}-{job.pk}. ' \
	       f'Pasang di server suara (faster-whisper) lalu isi STT_URL dan STT_MODEL di .env.'


class Command(BaseCommand):
	help = "Kerjakan antrean ekspor/latih suara dari halaman admin."

	def add_arguments(self, parser):
		parser.add_argument('--sekali', action='store_true', help='kerjakan yang ada lalu berhenti')
		parser.add_argument('--jeda', type=int, default=10, help='detik menunggu bila antrean kosong')

	def handle(self, *a, **o):
		while True:
			job = JobLatihan.objects.filter(status='menunggu').order_by('dibuat_pada', 'pk').first()
			if job is None:
				if o['sekali']:
					return
				time.sleep(o['jeda'])
				continue
			self.kerjakan(job)
			if o['sekali']:
				continue

	def kerjakan(self, job):
		job.status, job.mulai = 'berjalan', timezone.now()
		job.save(update_fields=['status', 'mulai'])
		try:
			if job.jenis == 'ekspor':
				_, ringkasan = _ekspor(job)
			else:
				ringkasan = _latih(job)
			job.status, job.catatan = 'selesai', _ringkas(ringkasan)
		except subprocess.TimeoutExpired:
			job.status, job.catatan = 'gagal', f'Melewati batas waktu ({settings.LATIH["TIMEOUT"]} detik) dan dihentikan.'
		except Exception as e:                           # apa pun galatnya, pekerjaan ditandai gagal dan pekerja lanjut
			job.status, job.catatan = 'gagal', _ringkas(str(e)) or type(e).__name__
		job.selesai = timezone.now()
		job.save(update_fields=['status', 'catatan', 'selesai'])
		self.stdout.write(f'{job}: {job.catatan[:200]}')
