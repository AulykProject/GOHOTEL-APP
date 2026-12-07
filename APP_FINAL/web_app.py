# File: web_app.py
# Antarmuka Web Sistem Manajemen Hotel — GoHotel

import re
from flask import Flask, render_template_string, request, redirect, url_for, flash
from services import GoHotelBusinessService

app = Flask(__name__)
app.secret_key = "gohotel_pms_executive_key"
service = GoHotelBusinessService()


def format_pesan_ui(pesan: str) -> str:
    """Membersihkan pesan dari backend agar tampil natural seperti aplikasi komersial."""
    pesan_bersih = re.sub(r"^\[[^\]]+\]\s*", "", pesan)
    pesan_bersih = re.sub(r"\s*\(\d+,\s*['\"][^'\"]+['\"]\)\.?", ".", pesan_bersih)
    pesan_bersih = re.sub(r":\s*\(\d+,\s*['\"][^'\"]+['\"]\)", ".", pesan_bersih)
    pesan_bersih = pesan_bersih.replace("UoW ", "").replace(" di tabel telepon_tamu", "")
    if "Pelanggaran keunikan" in pesan_bersih:
        return "Reservasi untuk tamu, kamar, dan tanggal check-in yang sama sudah terdaftar sebelumnya."
    if "Duplikasi identitas" in pesan_bersih or "Duplikasi/Pelanggaran" in pesan_bersih:
        return "Data gagal disimpan karena terdapat nomor identitas, email, atau nomor telepon yang duplikat."
    return pesan_bersih.strip()


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GoHotel — Property Management System</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
    <style>
        :root {
            --bg-app: #f1f5f9;
            --surface: #ffffff;
            --navy-900: #0f172a;
            --primary: #2563eb;
            --primary-dark: #1d4ed8;
            --border-subtle: #e2e8f0;
            --text-main: #0f172a;
            --text-muted: #64748b;
        }

        body {
            background-color: var(--bg-app);
            color: var(--text-main);
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            font-size: 0.915rem;
            -webkit-font-smoothing: antialiased;
        }

        /* Solid Single-Color Header */
        .hero-header {
            background-color: var(--navy-900);
            color: #ffffff;
            padding-bottom: 4.5rem;
            position: relative;
        }
        .topbar-inner {
            border-bottom: 1px solid rgba(255, 255, 255, 0.09);
            padding: 1rem 0;
        }
        .brand-logo {
            display: inline-flex;
            align-items: center;
            gap: 12px;
            font-weight: 800;
            font-size: 1.25rem;
            color: #ffffff;
            text-decoration: none;
            letter-spacing: -0.02em;
        }
        .brand-badge {
            width: 38px;
            height: 38px;
            border-radius: 11px;
            background-color: #f59e0b;
            color: #0f172a;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 1.15rem;
        }
        .status-live-pill {
            background-color: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.14);
            padding: 0.4rem 0.9rem;
            border-radius: 999px;
            font-size: 0.8rem;
            color: #e2e8f0;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        .pulse-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #22c55e;
            box-shadow: 0 0 0 4px rgba(34, 197, 94, 0.22);
        }
        .hero-content {
            padding-top: 1.75rem;
        }
        .hero-title {
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin-bottom: 0.3rem;
        }
        .hero-subtitle {
            color: #94a3b8;
            font-size: 0.9rem;
            margin: 0;
        }
        .revenue-box {
            background-color: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 14px;
            padding: 0.85rem 1.25rem;
        }

        /* Overlapping KPI Cards */
        .kpi-wrapper {
            margin-top: -3.1rem;
            position: relative;
            z-index: 10;
        }
        .kpi-card {
            background: var(--surface);
            border: 1px solid rgba(226, 232, 240, 0.9);
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.06), 0 4px 10px -2px rgba(15, 23, 42, 0.03);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            height: 100%;
        }
        .kpi-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 16px 30px -5px rgba(15, 23, 42, 0.1);
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-muted);
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.6rem;
            font-weight: 800;
            color: var(--text-main);
            line-height: 1.15;
            letter-spacing: -0.02em;
        }
        .kpi-icon-box {
            width: 46px;
            height: 46px;
            border-radius: 13px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            flex-shrink: 0;
        }

        /* Visual Room Status Board & Chart Card */
        .board-card {
            background: var(--surface);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 1.35rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
            height: 100%;
        }
        .room-tile {
            border: 1px solid #e2e8f0;
            border-radius: 13px;
            padding: 0.9rem 1rem;
            background: #ffffff;
            position: relative;
            overflow: hidden;
            transition: all 0.18s ease;
            height: 100%;
        }
        .room-tile:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.07);
        }
        .room-tile::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 4px;
        }
        .tile-tersedia::before { background-color: #16a34a; }
        .tile-terisi::before { background-color: #dc2626; }
        .tile-dibersihkan::before { background-color: #d97706; }

        /* Ready Unit Card inside Modal */
        .ready-unit-card {
            background-color: #f0fdf4;
            border: 1px solid #bbf7d0;
            border-radius: 12px;
            padding: 0.85rem 1rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
        }

        /* Modern Pill Navigation */
        .nav-modern {
            background: #e2e8f0;
            padding: 5px;
            border-radius: 13px;
            display: inline-flex;
            gap: 5px;
        }
        .nav-modern .nav-link {
            color: #475569;
            font-weight: 700;
            font-size: 0.88rem;
            padding: 0.6rem 1.3rem;
            border-radius: 10px;
            border: none;
            transition: all 0.18s ease;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        .nav-modern .nav-link:hover {
            color: var(--text-main);
        }
        .nav-modern .nav-link.active {
            background-color: var(--navy-900);
            color: #ffffff;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.18);
        }

        /* Panels & Tables */
        .panel-card {
            background: var(--surface);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
            overflow: visible;
        }
        .panel-header {
            padding: 1.2rem 1.45rem;
            border-bottom: 1px solid var(--border-subtle);
            background-color: var(--surface);
            border-radius: 16px 16px 0 0;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
        }
        .panel-title {
            font-size: 1.02rem;
            font-weight: 700;
            margin: 0;
            color: var(--text-main);
        }
        .panel-subtitle {
            font-size: 0.8rem;
            color: var(--text-muted);
            margin: 0;
        }
        .table thead th {
            background-color: #f8fafc;
            color: #475569;
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 0.85rem 1.2rem;
            border-bottom: 1px solid var(--border-subtle);
        }
        .table tbody td {
            padding: 0.9rem 1.2rem;
            border-bottom: 1px solid #f1f5f9;
            vertical-align: middle;
        }
        .table tbody tr:last-child td {
            border-bottom: none;
        }
        .table-hover tbody tr:hover {
            background-color: #f8fafc;
        }

        /* Status Pills */
        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 0.32rem 0.75rem;
            border-radius: 999px;
            font-size: 0.77rem;
            font-weight: 700;
        }
        .status-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
        }
        .pill-success { background-color: #dcfce7; color: #166534; }
        .pill-success .status-dot { background-color: #16a34a; }
        .pill-danger { background-color: #fee2e2; color: #991b1b; }
        .pill-danger .status-dot { background-color: #dc2626; }
        .pill-warning { background-color: #fef3c7; color: #92400e; }
        .pill-warning .status-dot { background-color: #d97706; }
        .pill-primary { background-color: #dbeafe; color: #1e40af; }
        .pill-primary .status-dot { background-color: #2563eb; }
        .pill-info { background-color: #e0f2fe; color: #075985; }
        .pill-info .status-dot { background-color: #0284c7; }
        .pill-neutral { background-color: #f1f5f9; color: #475569; }
        .pill-neutral .status-dot { background-color: #64748b; }

        /* Avatars & Chips */
        .avatar-circle {
            width: 38px;
            height: 38px;
            border-radius: 11px;
            background-color: #eff6ff;
            color: #1d4ed8;
            font-weight: 800;
            font-size: 0.82rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            border: 1px solid #bfdbfe;
        }
        .phone-chip {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background-color: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            padding: 0.25rem 0.6rem;
            font-size: 0.8rem;
            font-weight: 500;
            color: #1e293b;
        }
        .phone-chip-label {
            font-size: 0.7rem;
            color: #475569;
            background: #e2e8f0;
            padding: 1px 6px;
            border-radius: 5px;
            font-weight: 700;
        }
        .estimate-box {
            background-color: #eff6ff;
            border: 1px solid #bfdbfe;
            color: #1e3a8a;
            border-radius: 10px;
            padding: 0.55rem 0.95rem;
            font-size: 0.84rem;
            font-weight: 600;
        }

        /* Buttons & Inputs */
        .btn-primary {
            background-color: var(--primary);
            border: none;
            font-weight: 600;
            border-radius: 10px;
            box-shadow: 0 2px 6px rgba(37, 99, 235, 0.22);
        }
        .btn-primary:hover {
            background-color: var(--primary-dark);
        }
        .btn-soft-secondary {
            background-color: #f1f5f9;
            color: #334155;
            border: 1px solid #cbd5e1;
            font-weight: 600;
            border-radius: 9px;
        }
        .btn-soft-secondary:hover {
            background-color: #e2e8f0;
            color: #0f172a;
        }
        .btn-soft-primary {
            background-color: #eff6ff;
            color: #1d4ed8;
            border: 1px solid #bfdbfe;
            font-weight: 600;
            border-radius: 9px;
        }
        .btn-soft-primary:hover {
            background-color: #dbeafe;
            color: #1e3a8a;
        }
        .btn-icon {
            width: 33px;
            height: 33px;
            padding: 0;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: 9px;
        }
        .form-control, .form-select {
            border-radius: 10px;
            border-color: #cbd5e1;
            font-size: 0.88rem;
            padding: 0.55rem 0.85rem;
        }
        .form-control:focus, .form-select:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.14);
        }
        .form-label {
            font-size: 0.79rem;
            font-weight: 700;
            color: #334155;
            margin-bottom: 0.35rem;
        }
        .search-input {
            max-width: 240px;
            padding-left: 2.1rem;
            background-color: #f8fafc;
        }
        .search-wrap {
            position: relative;
        }
        .search-wrap i {
            position: absolute;
            left: 0.75rem;
            top: 50%;
            transform: translateY(-50%);
            color: #94a3b8;
        }

        /* Modal Dialog Styling */
        .modal-dialog {
            max-width: 480px;
            width: 92%;
            margin: 1.75rem auto;
        }
        .modal-content {
            background-color: #ffffff !important;
            border: 1px solid var(--border-subtle);
            border-radius: 18px;
            box-shadow: 0 25px 50px -12px rgba(15, 23, 42, 0.25);
            display: flex;
            flex-direction: column;
            width: 100%;
        }
        .modal-header {
            border-bottom: 1px solid var(--border-subtle);
            padding: 1.2rem 1.45rem;
        }
        .modal-body {
            padding: 1.4rem 1.45rem;
        }
        .modal-footer {
            border-top: 1px solid var(--border-subtle);
            padding: 0.95rem 1.45rem;
        }
    </style>
</head>
<body>

{% set total_kamar = daftar_kamar|length %}
{% set kamar_tersedia = daftar_kamar|selectattr('status_kamar', 'equalto', 'Tersedia')|list|length %}
{% set kamar_terisi = daftar_kamar|selectattr('status_kamar', 'equalto', 'Terisi')|list|length %}
{% set kamar_bersih = daftar_kamar|selectattr('status_kamar', 'equalto', 'Dibersihkan')|list|length %}
{% set okupansi = ((kamar_terisi / total_kamar) * 100)|round|int if total_kamar > 0 else 0 %}

<!-- SOLID SINGLE-COLOR HERO HEADER -->
<header class="hero-header">
    <div class="topbar-inner">
        <div class="container d-flex justify-content-between align-items-center">
            <a href="/" class="brand-logo">
                <span class="brand-badge"><i class="bi bi-buildings-fill"></i></span>
                <span>GoHotel <span class="fw-normal opacity-75">Suites</span></span>
            </a>
            <div class="status-live-pill">
                <span class="pulse-dot"></span>
                <span>Front Desk Aktif</span>
            </div>
        </div>
    </div>

    <div class="container hero-content">
        <div class="row align-items-center g-3">
            <div class="col-lg-7">
                <h1 class="hero-title">Operasional Reservasi & Kamar</h1>
                <p class="hero-subtitle">Pantau ketersediaan kamar, registrasi tamu, dan transaksi menginap secara langsung.</p>
            </div>
            <div class="col-lg-5 d-flex justify-content-lg-end">
                <div class="revenue-box d-flex align-items-center gap-4">
                    <div>
                        <div class="small text-uppercase" style="color:#94a3b8; font-size:0.7rem; letter-spacing:0.05em;">Okupansi</div>
                        <div class="fs-5 fw-bold text-white">{{ okupansi }}% <span class="small fw-normal text-warning">({{ kamar_terisi }}/{{ total_kamar }})</span></div>
                    </div>
                    <div style="width:1px; height:32px; background:rgba(255,255,255,0.14);"></div>
                    <div>
                        <div class="small text-uppercase" style="color:#94a3b8; font-size:0.7rem; letter-spacing:0.05em;">Total Pendapatan</div>
                        <div class="fs-5 fw-bold text-white">Rp {{ "{:,.0f}".format(total_pendapatan).replace(",", ".") }}</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</header>

<main class="container pb-5">

    <!-- OVERLAPPING KPI CARDS -->
    <div class="kpi-wrapper mb-4">
        <div class="row g-3">
            <div class="col-6 col-lg-3">
                <div class="kpi-card d-flex align-items-center justify-content-between">
                    <div>
                        <div class="kpi-label">Kamar Siap Huni</div>
                        <div class="kpi-value">{{ kamar_tersedia }} <span class="fs-6 fw-normal text-muted">Unit</span></div>
                    </div>
                    <div class="kpi-icon-box" style="background:#dcfce7; color:#16a34a;">
                        <i class="bi bi-door-open-fill"></i>
                    </div>
                </div>
            </div>
            <div class="col-6 col-lg-3">
                <div class="kpi-card d-flex align-items-center justify-content-between">
                    <div>
                        <div class="kpi-label">Sedang Terisi</div>
                        <div class="kpi-value">{{ kamar_terisi }} <span class="fs-6 fw-normal text-muted">Unit</span></div>
                    </div>
                    <div class="kpi-icon-box" style="background:#fee2e2; color:#dc2626;">
                        <i class="bi bi-key-fill"></i>
                    </div>
                </div>
            </div>
            <div class="col-6 col-lg-3">
                <div class="kpi-card d-flex align-items-center justify-content-between">
                    <div>
                        <div class="kpi-label">Housekeeping</div>
                        <div class="kpi-value">{{ kamar_bersih }} <span class="fs-6 fw-normal text-muted">Unit</span></div>
                    </div>
                    <div class="kpi-icon-box" style="background:#fef3c7; color:#d97706;">
                        <i class="bi bi-stars"></i>
                    </div>
                </div>
            </div>
            <div class="col-6 col-lg-3">
                <div class="kpi-card d-flex align-items-center justify-content-between">
                    <div>
                        <div class="kpi-label">Total Tamu</div>
                        <div class="kpi-value">{{ daftar_tamu|length }} <span class="fs-6 fw-normal text-muted">Orang</span></div>
                    </div>
                    <div class="kpi-icon-box" style="background:#dbeafe; color:#2563eb;">
                        <i class="bi bi-people-fill"></i>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- FLASH NOTIFICATIONS -->
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            {% for category, message in messages %}
                <div class="alert alert-{{ 'success' if category == 'success' else 'danger' }} border-0 shadow-sm rounded-4 d-flex align-items-center justify-content-between mb-4 py-3 px-4" role="alert">
                    <div class="d-flex align-items-center gap-3">
                        <i class="bi {{ 'bi-check-circle-fill text-success' if category == 'success' else 'bi-exclamation-octagon-fill text-danger' }} fs-4"></i>
                        <div class="fw-medium">{{ message }}</div>
                    </div>
                    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
                </div>
            {% endfor %}
        {% endif %}
    {% endwith %}

    <!-- VISUAL ROOM BOARD & REVENUE CHART ROW -->
    <div class="row g-4 mb-4">
        <!-- STATUS UNIT KAMAR -->
        <div class="col-lg-7">
            <div class="board-card d-flex flex-column justify-content-between">
                <div>
                    <div class="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">
                        <div class="d-flex align-items-center gap-2">
                            <i class="bi bi-grid-3x3-gap-fill text-primary"></i>
                            <h2 class="panel-title">Status Unit Kamar</h2>
                        </div>
                        <div class="d-flex align-items-center gap-3 small text-muted">
                            <span><i class="bi bi-circle-fill text-success me-1" style="font-size:0.55rem;"></i>Tersedia</span>
                            <span><i class="bi bi-circle-fill text-danger me-1" style="font-size:0.55rem;"></i>Terisi</span>
                            <span><i class="bi bi-circle-fill text-warning me-1" style="font-size:0.55rem;"></i>Dibersihkan</span>
                        </div>
                    </div>
                    <div class="row g-2">
                        {% for k in daftar_kamar %}
                        <div class="col-6 col-sm-4">
                            <div class="room-tile {% if k.status_kamar == 'Tersedia' %}tile-tersedia{% elif k.status_kamar == 'Terisi' %}tile-terisi{% else %}tile-dibersihkan{% endif %}">
                                <div class="d-flex justify-content-between align-items-start mb-1">
                                    <span class="fw-bold">Kamar {{ k.nomor_kamar }}</span>
                                    <span class="badge bg-light text-secondary border" style="font-size:0.68rem;">Lt. {{ k.lantai }}</span>
                                </div>
                                <div class="small text-muted mb-2">{{ k.tipe_kamar.nama_tipe }} · Rp {{ "{:,.0f}".format(k.tipe_kamar.harga_per_malam).replace(",", ".") }}</div>
                                <div class="d-flex justify-content-between align-items-center">
                                    {% if k.status_kamar == 'Tersedia' %}
                                        <span class="status-pill pill-success py-1 px-2" style="font-size:0.72rem;"><span class="status-dot"></span>Tersedia</span>
                                    {% elif k.status_kamar == 'Terisi' %}
                                        <span class="status-pill pill-danger py-1 px-2" style="font-size:0.72rem;"><span class="status-dot"></span>Terisi</span>
                                    {% else %}
                                        <span class="status-pill pill-warning py-1 px-2" style="font-size:0.72rem;"><span class="status-dot"></span>Dibersihkan</span>
                                        <form action="/kamar/edit/{{ k.id_kamar }}" method="POST" class="d-inline">
                                            <input type="hidden" name="nomor_kamar" value="{{ k.nomor_kamar }}">
                                            <input type="hidden" name="lantai" value="{{ k.lantai }}">
                                            <input type="hidden" name="id_tipe" value="{{ k.id_tipe }}">
                                            <input type="hidden" name="status_kamar" value="Tersedia">
                                            <button type="submit" class="btn btn-sm btn-success py-0 px-2" style="font-size:0.72rem;">Siap</button>
                                        </form>
                                    {% endif %}
                                </div>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </div>
            </div>
        </div>

        <!-- DIAGRAM PENDAPATAN BERDASARKAN TIPE KAMAR -->
        <div class="col-lg-5">
            <div class="board-card d-flex flex-column justify-content-between">
                <div>
                    <div class="d-flex justify-content-between align-items-center mb-1">
                        <div class="d-flex align-items-center gap-2">
                            <i class="bi bi-bar-chart-fill text-primary"></i>
                            <h2 class="panel-title">Pendapatan per Tipe Kamar</h2>
                        </div>
                        <span class="badge bg-light text-secondary border">Check-In & Check-Out</span>
                    </div>
                    <p class="panel-subtitle mb-3">Akumulasi pendapatan dari setiap kategori kamar</p>
                </div>

                <div style="position: relative; height: 195px; width: 100%;">
                    <canvas id="chartPendapatanTipe"></canvas>
                </div>

                <div class="border-top pt-2 mt-3 d-flex justify-content-between align-items-center small">
                    <span class="text-muted">Total Pemasukan Aktif & Selesai</span>
                    <span class="fw-bold text-dark">Rp {{ "{:,.0f}".format(total_pendapatan).replace(",", ".") }}</span>
                </div>
            </div>
        </div>
    </div>

    <!-- NAVIGATION TABS -->
    <div class="d-flex justify-content-between align-items-center flex-wrap gap-3 mb-4">
        <ul class="nav nav-modern" id="mainTab" role="tablist">
            <li class="nav-item" role="presentation">
                <button class="nav-link {{ 'active' if active_tab == 'reservasi' else '' }}" data-bs-toggle="pill" data-bs-target="#tab-reservasi" type="button">
                    <i class="bi bi-calendar2-check"></i> Reservasi
                </button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link {{ 'active' if active_tab == 'tamu' else '' }}" data-bs-toggle="pill" data-bs-target="#tab-tamu" type="button">
                    <i class="bi bi-person-vcard"></i> Data Tamu
                </button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link {{ 'active' if active_tab == 'kamar' else '' }}" data-bs-toggle="pill" data-bs-target="#tab-kamar" type="button">
                    <i class="bi bi-sliders"></i> Kamar & Tarif
                </button>
            </li>
        </ul>
    </div>

    <div class="tab-content">

        <!-- =================================================================== -->
        <!-- TAB 1: RESERVASI                                                    -->
        <!-- =================================================================== -->
        <div class="tab-pane fade {{ 'show active' if active_tab == 'reservasi' else '' }}" id="tab-reservasi">

            <!-- FORM RESERVASI BARU -->
            <div class="panel-card mb-4">
                <div class="panel-header">
                    <div>
                        <h2 class="panel-title">Buat Reservasi Baru</h2>
                        <p class="panel-subtitle">Pilih tamu, unit kamar, dan jadwal menginap</p>
                    </div>
                    <div id="estimasiBiaya" class="estimate-box">
                        <i class="bi bi-calculator me-1"></i> <span id="teksEstimasi">Menghitung estimasi biaya...</span>
                    </div>
                </div>
                <div class="p-4">
                    <form action="/reservasi/tambah" method="POST" class="row g-3 align-items-end">
                        <div class="col-md-3">
                            <label class="form-label">Nama Tamu</label>
                            <select name="id_tamu" class="form-select" required>
                                {% for tm in daftar_tamu %}
                                <option value="{{ tm.id_tamu }}">{{ tm.nama_tamu }} ({{ tm.no_identitas }})</option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="col-md-3">
                            <label class="form-label">Pilih Kamar</label>
                            <select name="id_kamar" id="selectKamar" class="form-select" required>
                                {% for k in daftar_kamar %}
                                <option value="{{ k.id_kamar }}" data-harga="{{ k.tipe_kamar.harga_per_malam|int }}">
                                    Kamar {{ k.nomor_kamar }} · {{ k.tipe_kamar.nama_tipe }} ({{ k.status_kamar }})
                                </option>
                                {% endfor %}
                            </select>
                        </div>
                        <div class="col-md-2">
                            <label class="form-label">Check-In</label>
                            <input type="date" name="tgl_checkin" id="inputCheckin" class="form-control" value="2026-12-25" required>
                        </div>
                        <div class="col-md-2">
                            <label class="form-label">Check-Out</label>
                            <input type="date" name="tgl_checkout" id="inputCheckout" class="form-control" value="2026-12-27" required>
                        </div>
                        <div class="col-md-2">
                            <label class="form-label">Status</label>
                            <select name="status_awal" class="form-select">
                                <option value="Check-In">Check-In</option>
                                <option value="Booking">Booking</option>
                            </select>
                        </div>
                        <div class="col-12 d-flex justify-content-end pt-1">
                            <button type="submit" class="btn btn-primary px-4 py-2">
                                <i class="bi bi-check2-circle me-1"></i> Simpan Reservasi
                            </button>
                        </div>
                    </form>
                </div>
            </div>

            <!-- TABEL DAFTAR RESERVASI -->
            <div class="panel-card">
                <div class="panel-header">
                    <div>
                        <h2 class="panel-title">Daftar Reservasi</h2>
                        <p class="panel-subtitle">Riwayat pemesanan — status maupun detail reservasi tetap dapat diubah jika terjadi kesalahan input</p>
                    </div>
                    <div class="search-wrap">
                        <i class="bi bi-search"></i>
                        <input type="text" id="searchReservasi" class="form-control form-control-sm search-input" placeholder="Cari tamu / kamar...">
                    </div>
                </div>
                <div class="table-responsive">
                    <table class="table table-hover align-middle" id="tabelReservasi">
                        <thead>
                            <tr>
                                <th>No. Res</th>
                                <th>Tamu</th>
                                <th>Kamar</th>
                                <th>Jadwal Menginap</th>
                                <th>Total Biaya</th>
                                <th>Status</th>
                                <th class="text-end">Tindakan</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for r in daftar_reservasi %}
                            <tr>
                                <td class="fw-bold text-muted">#{{ "%03d"|format(r.id_reservasi) }}</td>
                                <td>
                                    <div class="fw-bold">{{ r.tamu.nama_tamu }}</div>
                                    <div class="small text-muted">{{ r.tamu.no_identitas }}</div>
                                </td>
                                <td>
                                    <span class="badge bg-light text-dark border px-2 py-1 fw-bold">Kamar {{ r.kamar.nomor_kamar }}</span>
                                    <div class="small text-muted mt-1">Lantai {{ r.kamar.lantai }}</div>
                                </td>
                                <td>
                                    <div class="fw-medium">{{ r.tgl_checkin.strftime('%d %b %Y') }} &rarr; {{ r.tgl_checkout.strftime('%d %b %Y') }}</div>
                                    <div class="small text-muted">{{ r.jumlah_hari }} malam</div>
                                </td>
                                <td class="fw-bold">Rp {{ "{:,.0f}".format(r.total_bayar).replace(",", ".") }}</td>
                                <td>
                                    {% if r.status_reservasi == 'Check-In' %}
                                        <span class="status-pill pill-primary"><span class="status-dot"></span>Check-In</span>
                                    {% elif r.status_reservasi == 'Check-Out' %}
                                        <span class="status-pill pill-success"><span class="status-dot"></span>Check-Out</span>
                                    {% elif r.status_reservasi == 'Booking' %}
                                        <span class="status-pill pill-info"><span class="status-dot"></span>Booking</span>
                                    {% else %}
                                        <span class="status-pill pill-neutral"><span class="status-dot"></span>Batal</span>
                                    {% endif %}
                                </td>
                                <td class="text-end">
                                    <div class="d-inline-flex align-items-center gap-1">
                                        {% if r.status_reservasi == 'Booking' %}
                                            <form action="/reservasi/status/{{ r.id_reservasi }}/Check-In" method="POST" class="d-inline">
                                                <button class="btn btn-sm btn-primary">Check-In</button>
                                            </form>
                                        {% elif r.status_reservasi == 'Check-In' %}
                                            <form action="/reservasi/status/{{ r.id_reservasi }}/Check-Out" method="POST" class="d-inline">
                                                <button class="btn btn-sm btn-success">Check-Out</button>
                                            </form>
                                        {% endif %}

                                        <!-- DROPDOWN UBAH STATUS -->
                                        <div class="dropdown d-inline">
                                            <button class="btn btn-sm btn-soft-secondary dropdown-toggle" type="button" data-bs-toggle="dropdown" aria-expanded="false">
                                                Status
                                            </button>
                                            <ul class="dropdown-menu dropdown-menu-end shadow-sm border">
                                                <li><h6 class="dropdown-header small">Ubah Status ke:</h6></li>
                                                {% for st in ['Booking', 'Check-In', 'Check-Out', 'Batal'] %}
                                                    {% if st != r.status_reservasi %}
                                                    <li>
                                                        <form action="/reservasi/status/{{ r.id_reservasi }}/{{ st }}" method="POST">
                                                            <button type="submit" class="dropdown-item small">{{ st }}</button>
                                                        </form>
                                                    </li>
                                                    {% endif %}
                                                {% endfor %}
                                            </ul>
                                        </div>

                                        <!-- TOMBOL EDIT LENGKAP RESERVASI -->
                                        <button type="button" class="btn btn-sm btn-soft-secondary btn-icon" data-bs-toggle="modal" data-bs-target="#modalEditReservasi{{ r.id_reservasi }}" title="Edit Detail Reservasi">
                                            <i class="bi bi-pencil"></i>
                                        </button>

                                        <!-- TOMBOL HAPUS RESERVASI -->
                                        <form action="/reservasi/hapus/{{ r.id_reservasi }}" method="POST" class="d-inline" onsubmit="return confirm('Hapus riwayat reservasi #{{ '%03d'|format(r.id_reservasi) }}?');">
                                            <button class="btn btn-sm btn-outline-danger btn-icon" title="Hapus"><i class="bi bi-trash"></i></button>
                                        </form>
                                    </div>
                                </td>
                            </tr>
                            {% else %}
                            <tr>
                                <td colspan="7" class="text-center py-4 text-muted">Belum ada data reservasi.</td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- =================================================================== -->
        <!-- TAB 2: DATA TAMU & KONTAK                                           -->
        <!-- =================================================================== -->
        <div class="tab-pane fade {{ 'show active' if active_tab == 'tamu' else '' }}" id="tab-tamu">
            <div class="panel-card">
                <div class="panel-header">
                    <div>
                        <h2 class="panel-title">Direktori Tamu</h2>
                        <p class="panel-subtitle">Kelola identitas tamu dan nomor kontak yang dapat dihubungi</p>
                    </div>
                    <div class="d-flex align-items-center gap-2">
                        <div class="search-wrap">
                            <i class="bi bi-search"></i>
                            <input type="text" id="searchTamu" class="form-control form-control-sm search-input" placeholder="Cari nama / KTP...">
                        </div>
                        <button class="btn btn-primary btn-sm px-3 py-2" data-bs-toggle="modal" data-bs-target="#modalTambahTamu">
                            <i class="bi bi-person-plus-fill me-1"></i> Tamu Baru
                        </button>
                    </div>
                </div>
                <div class="table-responsive">
                    <table class="table table-hover align-middle" id="tabelTamu">
                        <thead>
                            <tr>
                                <th>Nama Tamu</th>
                                <th>No. Identitas (KTP)</th>
                                <th>Email</th>
                                <th>Nomor Telepon</th>
                                <th class="text-end">Tindakan</th>
                            </tr>
                        </thead>
                        <tbody>
                            {% for tm in daftar_tamu %}
                            <tr>
                                <td>
                                    <div class="d-flex align-items-center gap-3">
                                        <div class="avatar-circle">{{ tm.nama_tamu[:2]|upper }}</div>
                                        <div>
                                            <div class="fw-bold">{{ tm.nama_tamu }}</div>
                                            <div class="small text-muted">ID Tamu #{{ tm.id_tamu }}</div>
                                        </div>
                                    </div>
                                </td>
                                <td class="fw-medium text-muted">{{ tm.no_identitas }}</td>
                                <td class="text-muted">{{ tm.email or '—' }}</td>
                                <td>
                                    <div class="d-flex flex-wrap align-items-center gap-1">
                                        {% for tel in tm.daftar_telepon %}
                                            <form action="/telepon/hapus" method="POST" class="d-inline">
                                                <input type="hidden" name="id_tamu" value="{{ tm.id_tamu }}">
                                                <input type="hidden" name="no_telp" value="{{ tel.no_telp }}">
                                                <span class="phone-chip">
                                                    <i class="bi bi-telephone text-primary" style="font-size:0.72rem;"></i>
                                                    <span>{{ tel.no_telp }}</span>
                                                    <span class="phone-chip-label">{{ tel.keterangan }}</span>
                                                    <button type="submit" class="btn-close ms-1" style="font-size: 0.55rem;" title="Hapus nomor"></button>
                                                </span>
                                            </form>
                                        {% endfor %}
                                        <button type="button" class="btn btn-sm btn-soft-secondary py-1 px-2" style="font-size: 0.76rem;" data-bs-toggle="modal" data-bs-target="#modalTambahTelp{{ tm.id_tamu }}">
                                            <i class="bi bi-plus"></i> Nomor
                                        </button>
                                    </div>
                                </td>
                                <td class="text-end">
                                    <div class="d-inline-flex gap-1">
                                        <button class="btn btn-sm btn-soft-secondary btn-icon" data-bs-toggle="modal" data-bs-target="#modalEditTamu{{ tm.id_tamu }}" title="Edit Tamu">
                                            <i class="bi bi-pencil"></i>
                                        </button>
                                        <form action="/tamu/hapus/{{ tm.id_tamu }}" method="POST" class="d-inline" onsubmit="return confirm('Hapus data tamu {{ tm.nama_tamu }}?');">
                                            <button type="submit" class="btn btn-sm btn-outline-danger btn-icon" title="Hapus Tamu">
                                                <i class="bi bi-trash"></i>
                                            </button>
                                        </form>
                                    </div>
                                </td>
                            </tr>
                            {% endfor %}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- =================================================================== -->
        <!-- TAB 3: KAMAR & TARIF                                                -->
        <!-- =================================================================== -->
        <div class="tab-pane fade {{ 'show active' if active_tab == 'kamar' else '' }}" id="tab-kamar">
            <div class="row g-4">
                <!-- KATEGORI TIPE KAMAR -->
                <div class="col-lg-5">
                    <div class="panel-card">
                        <div class="panel-header">
                            <div>
                                <h2 class="panel-title">Kategori & Tarif</h2>
                                <p class="panel-subtitle">Klik "Cek Ready" untuk melihat kamar siap huni</p>
                            </div>
                            <button class="btn btn-soft-secondary btn-sm" data-bs-toggle="modal" data-bs-target="#modalTambahTipe">
                                <i class="bi bi-plus-lg me-1"></i> Kategori
                            </button>
                        </div>
                        <div class="table-responsive">
                            <table class="table table-hover align-middle">
                                <thead>
                                    <tr>
                                        <th>Tipe Kamar</th>
                                        <th>Tarif / Malam</th>
                                        <th class="text-end">Aksi</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for t in daftar_tipe %}
                                    <tr>
                                        <td>
                                            <div class="fw-bold">{{ t.nama_tipe }}</div>
                                            <div class="small text-muted"><i class="bi bi-person me-1"></i>Maks. {{ t.kapasitas_maksimal }} orang</div>
                                        </td>
                                        <td class="fw-bold text-primary">Rp {{ "{:,.0f}".format(t.harga_per_malam).replace(",", ".") }}</td>
                                        <td class="text-end">
                                            <div class="d-inline-flex align-items-center gap-1">
                                                <!-- TOMBOL CEK KAMAR READY PER TIPE -->
                                                <button type="button" class="btn btn-sm btn-soft-primary px-2" data-bs-toggle="modal" data-bs-target="#modalCekTipe{{ t.id_tipe }}" title="Lihat Nomor Kamar Ready">
                                                    <i class="bi bi-door-open me-1"></i>Cek Ready
                                                </button>
                                                <button class="btn btn-sm btn-soft-secondary btn-icon" data-bs-toggle="modal" data-bs-target="#modalEditTipe{{ t.id_tipe }}" title="Edit">
                                                    <i class="bi bi-pencil"></i>
                                                </button>
                                                <form action="/tipe/hapus/{{ t.id_tipe }}" method="POST" class="d-inline" onsubmit="return confirm('Hapus kategori {{ t.nama_tipe }}?');">
                                                    <button class="btn btn-sm btn-outline-danger btn-icon" title="Hapus">
                                                        <i class="bi bi-trash"></i>
                                                    </button>
                                                </form>
                                            </div>
                                        </td>
                                    </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>

                <!-- DAFTAR UNIT KAMAR -->
                <div class="col-lg-7">
                    <div class="panel-card">
                        <div class="panel-header">
                            <div>
                                <h2 class="panel-title">Daftar Unit Kamar</h2>
                                <p class="panel-subtitle">Kelola unit kamar dan status kebersihan</p>
                            </div>
                            <button class="btn btn-primary btn-sm px-3" data-bs-toggle="modal" data-bs-target="#modalTambahKamar">
                                <i class="bi bi-plus-lg me-1"></i> Tambah Kamar
                            </button>
                        </div>
                        <div class="table-responsive">
                            <table class="table table-hover align-middle">
                                <thead>
                                    <tr>
                                        <th>No. Kamar</th>
                                        <th>Kategori</th>
                                        <th>Status</th>
                                        <th class="text-end">Aksi</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for k in daftar_kamar %}
                                    <tr>
                                        <td>
                                            <div class="fw-bold">Kamar {{ k.nomor_kamar }}</div>
                                            <div class="small text-muted">Lantai {{ k.lantai }}</div>
                                        </td>
                                        <td>
                                            <div class="fw-medium">{{ k.tipe_kamar.nama_tipe }}</div>
                                            <div class="small text-muted">Rp {{ "{:,.0f}".format(k.tipe_kamar.harga_per_malam).replace(",", ".") }} / malam</div>
                                        </td>
                                        <td>
                                            {% if k.status_kamar == 'Tersedia' %}
                                                <span class="status-pill pill-success"><span class="status-dot"></span>Tersedia</span>
                                            {% elif k.status_kamar == 'Terisi' %}
                                                <span class="status-pill pill-danger"><span class="status-dot"></span>Terisi</span>
                                            {% else %}
                                                <span class="status-pill pill-warning"><span class="status-dot"></span>Dibersihkan</span>
                                            {% endif %}
                                        </td>
                                        <td class="text-end">
                                            <div class="d-inline-flex gap-1">
                                                {% if k.status_kamar == 'Dibersihkan' %}
                                                <form action="/kamar/edit/{{ k.id_kamar }}" method="POST" class="d-inline">
                                                    <input type="hidden" name="nomor_kamar" value="{{ k.nomor_kamar }}">
                                                    <input type="hidden" name="lantai" value="{{ k.lantai }}">
                                                    <input type="hidden" name="id_tipe" value="{{ k.id_tipe }}">
                                                    <input type="hidden" name="status_kamar" value="Tersedia">
                                                    <button type="submit" class="btn btn-sm btn-outline-success px-2" title="Tandai Selesai Dibersihkan">
                                                        <i class="bi bi-check-lg"></i> Siap
                                                    </button>
                                                </form>
                                                {% endif %}
                                                <button class="btn btn-sm btn-soft-secondary btn-icon" data-bs-toggle="modal" data-bs-target="#modalEditKamar{{ k.id_kamar }}" title="Edit Kamar">
                                                    <i class="bi bi-pencil"></i>
                                                </button>
                                                <form action="/kamar/hapus/{{ k.id_kamar }}" method="POST" class="d-inline" onsubmit="return confirm('Hapus unit kamar {{ k.nomor_kamar }}?');">
                                                    <button class="btn btn-sm btn-outline-danger btn-icon" title="Hapus Kamar">
                                                        <i class="bi bi-trash"></i>
                                                    </button>
                                                </form>
                                            </div>
                                        </td>
                                    </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>

    </div>
</main>

<!-- ======================================================================= -->
<!-- SEMUA MODAL (DI LUAR TABEL & MAIN)                                      -->
<!-- ======================================================================= -->

<!-- MODAL CEK KETERSEDIAAN PER TIPE KAMAR -->
{% for t in daftar_tipe %}
{% set unit_tipe = daftar_kamar|selectattr('id_tipe', 'equalto', t.id_tipe)|list %}
{% set unit_ready = unit_tipe|selectattr('status_kamar', 'equalto', 'Tersedia')|list %}
{% set unit_lain = unit_tipe|rejectattr('status_kamar', 'equalto', 'Tersedia')|list %}
<div class="modal fade" id="modalCekTipe{{ t.id_tipe }}" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
            <div class="modal-header">
                <div>
                    <h5 class="modal-title fs-6 fw-bold mb-0">Ketersediaan Kamar — {{ t.nama_tipe }}</h5>
                    <div class="small text-muted">Tarif Rp {{ "{:,.0f}".format(t.harga_per_malam).replace(",", ".") }} / malam · Maks. {{ t.kapasitas_maksimal }} orang</div>
                </div>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <!-- Ringkasan Jumlah -->
                <div class="d-flex align-items-center justify-content-between p-3 rounded-3 mb-3" style="background-color:#f8fafc; border:1px solid #e2e8f0;">
                    <div>
                        <div class="small text-muted fw-semibold">Jumlah Kamar Ready</div>
                        <div class="fs-5 fw-bold {{ 'text-success' if unit_ready|length > 0 else 'text-danger' }}">
                            {{ unit_ready|length }} dari {{ unit_tipe|length }} Unit Tersedia
                        </div>
                    </div>
                    <span class="status-pill {{ 'pill-success' if unit_ready|length > 0 else 'pill-danger' }}">
                        <span class="status-dot"></span>{{ 'Tersedia' if unit_ready|length > 0 else 'Penuh' }}
                    </span>
                </div>

                <!-- Daftar Nomor Kamar yang Ready -->
                <div class="form-label mb-2">Nomor Kamar yang Siap Huni:</div>
                {% if unit_ready|length > 0 %}
                    <div class="row g-2 mb-3">
                        {% for k in unit_ready %}
                        <div class="col-6">
                            <div class="ready-unit-card">
                                <div>
                                    <div class="fw-bold text-dark">Kamar {{ k.nomor_kamar }}</div>
                                    <div class="small text-success fw-medium">Lantai {{ k.lantai }} · Ready</div>
                                </div>
                                <button type="button" class="btn btn-sm btn-success py-1 px-2" onclick="pilihKamarDanReservasi({{ k.id_kamar }})">
                                    Pesan
                                </button>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                {% else %}
                    <div class="p-3 rounded-3 text-center text-muted small mb-3" style="background-color:#fef2f2; border:1px solid #fecaca;">
                        Tidak ada unit kamar <strong>{{ t.nama_tipe }}</strong> yang tersedia saat ini.
                    </div>
                {% endif %}

                <!-- Unit Lain pada Tipe Ini (jika ada) -->
                {% if unit_lain|length > 0 %}
                    <div class="border-top pt-3">
                        <div class="small text-muted fw-semibold mb-2">Unit Lain pada Kategori Ini:</div>
                        <div class="d-flex flex-wrap gap-2">
                            {% for k in unit_lain %}
                            <span class="badge bg-light text-dark border py-2 px-2 fw-normal">
                                Kamar {{ k.nomor_kamar }} (Lt. {{ k.lantai }}) —
                                <strong class="{{ 'text-danger' if k.status_kamar == 'Terisi' else 'text-warning' }}">{{ k.status_kamar }}</strong>
                            </span>
                            {% endfor %}
                        </div>
                    </div>
                {% endif %}
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Tutup</button>
            </div>
        </div>
    </div>
</div>
{% endfor %}

<!-- 0. MODAL EDIT RESERVASI -->
{% for r in daftar_reservasi %}
<div class="modal fade" id="modalEditReservasi{{ r.id_reservasi }}" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/reservasi/edit/{{ r.id_reservasi }}" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Ubah Data Reservasi #{{ "%03d"|format(r.id_reservasi) }}</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="mb-3">
                    <label class="form-label">Nama Tamu</label>
                    <select name="id_tamu" class="form-select" required>
                        {% for tm in daftar_tamu %}
                        <option value="{{ tm.id_tamu }}" {{ 'selected' if tm.id_tamu == r.id_tamu else '' }}>
                            {{ tm.nama_tamu }} ({{ tm.no_identitas }})
                        </option>
                        {% endfor %}
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label">Unit Kamar</label>
                    <select name="id_kamar" class="form-select" required>
                        {% for k in daftar_kamar %}
                        <option value="{{ k.id_kamar }}" {{ 'selected' if k.id_kamar == r.id_kamar else '' }}>
                            Kamar {{ k.nomor_kamar }} · {{ k.tipe_kamar.nama_tipe }} ({{ k.status_kamar }})
                        </option>
                        {% endfor %}
                    </select>
                </div>
                <div class="row g-3 mb-3">
                    <div class="col-6">
                        <label class="form-label">Check-In</label>
                        <input type="date" name="tgl_checkin" class="form-control" value="{{ r.tgl_checkin }}" required>
                    </div>
                    <div class="col-6">
                        <label class="form-label">Check-Out</label>
                        <input type="date" name="tgl_checkout" class="form-control" value="{{ r.tgl_checkout }}" required>
                    </div>
                </div>
                <div>
                    <label class="form-label">Status Reservasi</label>
                    <select name="status_reservasi" class="form-select">
                        {% for st in ['Booking', 'Check-In', 'Check-Out', 'Batal'] %}
                        <option value="{{ st }}" {{ 'selected' if st == r.status_reservasi else '' }}>{{ st }}</option>
                        {% endfor %}
                    </select>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
            </div>
        </form>
    </div>
</div>
{% endfor %}

<!-- 1. MODAL TAMBAH TAMU BARU -->
<div class="modal fade" id="modalTambahTamu" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/tamu/tambah" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Registrasi Tamu Baru</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="row g-3 mb-3">
                    <div class="col-6">
                        <label class="form-label">Nomor Identitas (KTP)</label>
                        <input type="text" name="no_identitas" class="form-control" placeholder="5101010101010099" required>
                    </div>
                    <div class="col-6">
                        <label class="form-label">Nama Lengkap</label>
                        <input type="text" name="nama_tamu" class="form-control" placeholder="Putu Dharma" required>
                    </div>
                </div>
                <div class="mb-3">
                    <label class="form-label">Alamat Email <span class="text-muted fw-normal">(Opsional)</span></label>
                    <input type="email" name="email" class="form-control" placeholder="nama@email.com">
                </div>
                <div class="row g-2 mb-2">
                    <div class="col-7">
                        <label class="form-label">Nomor Telepon Utama</label>
                        <input type="text" name="telp1" class="form-control" placeholder="081234567890" required>
                    </div>
                    <div class="col-5">
                        <label class="form-label">Label</label>
                        <select name="ket1" class="form-select">
                            <option value="Utama">Utama</option>
                            <option value="Kontak Darurat">Kontak Darurat</option>
                            <option value="Kantor">Kantor</option>
                        </select>
                    </div>
                </div>
                <div class="row g-2">
                    <div class="col-7">
                        <label class="form-label">Nomor Cadangan <span class="text-muted fw-normal">(Opsional)</span></label>
                        <input type="text" name="telp2" class="form-control" placeholder="081987654321">
                    </div>
                    <div class="col-5">
                        <label class="form-label">Label</label>
                        <select name="ket2" class="form-select">
                            <option value="Kontak Darurat">Kontak Darurat</option>
                            <option value="Utama">Utama</option>
                            <option value="Kantor">Kantor</option>
                        </select>
                    </div>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Data Tamu</button>
            </div>
        </form>
    </div>
</div>

<!-- 2. MODAL EDIT TAMU & TAMBAH TELEPON PER TAMU -->
{% for tm in daftar_tamu %}
<div class="modal fade" id="modalTambahTelp{{ tm.id_tamu }}" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/telepon/tambah" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Tambah Nomor — {{ tm.nama_tamu }}</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <input type="hidden" name="id_tamu" value="{{ tm.id_tamu }}">
                <div class="mb-3">
                    <label class="form-label">Nomor Telepon</label>
                    <input type="text" name="no_telp" class="form-control" placeholder="Contoh: 081234567890" required>
                </div>
                <div>
                    <label class="form-label">Label Kontak</label>
                    <select name="keterangan" class="form-select">
                        <option value="Utama">Utama</option>
                        <option value="Kontak Darurat">Kontak Darurat</option>
                        <option value="Kantor">Kantor</option>
                    </select>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Nomor</button>
            </div>
        </form>
    </div>
</div>

<div class="modal fade" id="modalEditTamu{{ tm.id_tamu }}" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/tamu/edit/{{ tm.id_tamu }}" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Ubah Profil Tamu</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="mb-3">
                    <label class="form-label">Nomor Identitas (KTP)</label>
                    <input type="text" name="no_identitas" class="form-control" value="{{ tm.no_identitas }}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">Nama Lengkap</label>
                    <input type="text" name="nama_tamu" class="form-control" value="{{ tm.nama_tamu }}" required>
                </div>
                <div>
                    <label class="form-label">Alamat Email</label>
                    <input type="email" name="email" class="form-control" value="{{ tm.email or '' }}">
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
            </div>
        </form>
    </div>
</div>
{% endfor %}

<!-- 3. MODAL TAMBAH & EDIT TIPE KAMAR -->
<div class="modal fade" id="modalTambahTipe" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/tipe/tambah" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Tambah Kategori Kamar</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="mb-3">
                    <label class="form-label">Nama Kategori</label>
                    <input type="text" name="nama_tipe" class="form-control" placeholder="Contoh: Presidential Suite" required>
                </div>
                <div class="row g-3">
                    <div class="col-7">
                        <label class="form-label">Tarif per Malam (Rp)</label>
                        <input type="number" step="any" name="harga_per_malam" class="form-control" placeholder="1500000" required>
                    </div>
                    <div class="col-5">
                        <label class="form-label">Kapasitas (Orang)</label>
                        <input type="number" name="kapasitas_maksimal" class="form-control" value="2" required>
                    </div>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Kategori</button>
            </div>
        </form>
    </div>
</div>

{% for t in daftar_tipe %}
<div class="modal fade" id="modalEditTipe{{ t.id_tipe }}" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/tipe/edit/{{ t.id_tipe }}" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Ubah Kategori Kamar</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="mb-3">
                    <label class="form-label">Nama Kategori</label>
                    <input type="text" name="nama_tipe" class="form-control" value="{{ t.nama_tipe }}" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">Tarif per Malam (Rp)</label>
                    <input type="number" step="any" name="harga_per_malam" class="form-control" value="{{ t.harga_per_malam|int }}" required>
                </div>
                <div>
                    <label class="form-label">Kapasitas Tamu</label>
                    <input type="number" name="kapasitas_maksimal" class="form-control" value="{{ t.kapasitas_maksimal }}" required>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
            </div>
        </form>
    </div>
</div>
{% endfor %}

<!-- 4. MODAL TAMBAH & EDIT UNIT KAMAR -->
<div class="modal fade" id="modalTambahKamar" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/kamar/tambah" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Tambah Unit Kamar Baru</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="row g-3 mb-3">
                    <div class="col-6">
                        <label class="form-label">Nomor Kamar</label>
                        <input type="text" name="nomor_kamar" class="form-control" placeholder="Contoh: 302" required>
                    </div>
                    <div class="col-6">
                        <label class="form-label">Lantai</label>
                        <input type="number" name="lantai" class="form-control" value="3" required>
                    </div>
                </div>
                <div>
                    <label class="form-label">Kategori Kamar</label>
                    <select name="id_tipe" class="form-select" required>
                        {% for t in daftar_tipe %}
                        <option value="{{ t.id_tipe }}">{{ t.nama_tipe }} — Rp {{ "{:,.0f}".format(t.harga_per_malam).replace(",", ".") }}/malam</option>
                        {% endfor %}
                    </select>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Unit Kamar</button>
            </div>
        </form>
    </div>
</div>

{% for k in daftar_kamar %}
<div class="modal fade" id="modalEditKamar{{ k.id_kamar }}" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <form action="/kamar/edit/{{ k.id_kamar }}" method="POST" class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title fs-6 fw-bold">Ubah Data Kamar {{ k.nomor_kamar }}</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <div class="row g-3 mb-3">
                    <div class="col-6">
                        <label class="form-label">Nomor Kamar</label>
                        <input type="text" name="nomor_kamar" class="form-control" value="{{ k.nomor_kamar }}" required>
                    </div>
                    <div class="col-6">
                        <label class="form-label">Lantai</label>
                        <input type="number" name="lantai" class="form-control" value="{{ k.lantai }}" required>
                    </div>
                </div>
                <div class="mb-3">
                    <label class="form-label">Kategori Kamar</label>
                    <select name="id_tipe" class="form-select">
                        {% for t in daftar_tipe %}
                        <option value="{{ t.id_tipe }}" {{ 'selected' if t.id_tipe == k.id_tipe else '' }}>{{ t.nama_tipe }}</option>
                        {% endfor %}
                    </select>
                </div>
                <div>
                    <label class="form-label">Status Kamar</label>
                    <select name="status_kamar" class="form-select">
                        <option value="Tersedia" {{ 'selected' if k.status_kamar == 'Tersedia' else '' }}>Tersedia</option>
                        <option value="Terisi" {{ 'selected' if k.status_kamar == 'Terisi' else '' }}>Terisi</option>
                        <option value="Dibersihkan" {{ 'selected' if k.status_kamar == 'Dibersihkan' else '' }}>Dibersihkan</option>
                    </select>
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-soft-secondary" data-bs-dismiss="modal">Batal</button>
                <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
            </div>
        </form>
    </div>
</div>
{% endfor %}

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<script>
    // Pintasan dari Modal Cek Ready langsung ke Form Reservasi
    function pilihKamarDanReservasi(idKamar) {
        document.querySelectorAll('.modal.show').forEach(modalEl => {
            const instance = bootstrap.Modal.getInstance(modalEl);
            if (instance) instance.hide();
        });
        const tabTrigger = document.querySelector('[data-bs-target="#tab-reservasi"]');
        if (tabTrigger) {
            bootstrap.Tab.getOrCreateInstance(tabTrigger).show();
        }
        const selectKamar = document.getElementById('selectKamar');
        if (selectKamar) {
            selectKamar.value = String(idKamar);
            hitungEstimasi();
            selectKamar.focus();
        }
        window.scrollTo({ top: 380, behavior: 'smooth' });
    }

    // Diagram Batang Pendapatan per Tipe Kamar
    const ctxTipe = document.getElementById('chartPendapatanTipe');
    if (ctxTipe) {
        const labelTipe = {{ chart_labels | tojson }};
        const nilaiPendapatan = {{ chart_values | tojson }};
        const jumlahTransaksi = {{ chart_counts | tojson }};
        const paletWarna = ['#0f172a', '#2563eb', '#d97706', '#0d9488', '#6366f1'];

        new Chart(ctxTipe, {
            type: 'bar',
            data: {
                labels: labelTipe,
                datasets: [{
                    label: 'Pendapatan (Rp)',
                    data: nilaiPendapatan,
                    backgroundColor: labelTipe.map((_, i) => paletWarna[i % paletWarna.length]),
                    borderRadius: 8,
                    maxBarThickness: 46
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#0f172a',
                        padding: 10,
                        cornerRadius: 8,
                        callbacks: {
                            label: function(ctx) {
                                const val = ctx.parsed.y || 0;
                                const trx = jumlahTransaksi[ctx.dataIndex] || 0;
                                return ` Rp ${val.toLocaleString('id-ID')} (${trx} transaksi)`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { font: { family: "'Plus Jakarta Sans', sans-serif", weight: '600', size: 12 }, color: '#334155' }
                    },
                    y: {
                        beginAtZero: true,
                        border: { display: false },
                        grid: { color: '#f1f5f9' },
                        ticks: {
                            font: { family: "'Plus Jakarta Sans', sans-serif", size: 11 },
                            color: '#64748b',
                            callback: function(value) {
                                if (value >= 1000000) return 'Rp ' + (value / 1000000) + ' jt';
                                if (value >= 1000) return 'Rp ' + (value / 1000) + ' rb';
                                return 'Rp ' + value;
                            }
                        }
                    }
                }
            }
        });
    }

    // Kalkulator Estimasi Biaya Menginap Otomatis
    function hitungEstimasi() {
        const selectKamar = document.getElementById('selectKamar');
        const inputIn = document.getElementById('inputCheckin');
        const inputOut = document.getElementById('inputCheckout');
        const teks = document.getElementById('teksEstimasi');
        if (!selectKamar || !inputIn || !inputOut || !teks) return;

        const opsi = selectKamar.options[selectKamar.selectedIndex];
        const harga = parseInt(opsi.getAttribute('data-harga') || '0', 10);
        const dIn = new Date(inputIn.value);
        const dOut = new Date(inputOut.value);
        const selisihHari = Math.round((dOut - dIn) / (1000 * 60 * 60 * 24));

        if (selisihHari > 0) {
            const total = selisihHari * harga;
            teks.textContent = `${selisihHari} Malam · Estimasi: Rp ${total.toLocaleString('id-ID')}`;
        } else {
            teks.textContent = 'Tanggal check-out harus setelah check-in';
        }
    }

    document.getElementById('selectKamar')?.addEventListener('change', hitungEstimasi);
    document.getElementById('inputCheckin')?.addEventListener('change', hitungEstimasi);
    document.getElementById('inputCheckout')?.addEventListener('change', hitungEstimasi);
    hitungEstimasi();

    // Filter Pencarian Cepat Tabel
    function pasangFilterTabel(inputId, tableId) {
        const input = document.getElementById(inputId);
        const table = document.getElementById(tableId);
        if (!input || !table) return;

        input.addEventListener('keyup', function () {
            const kata = this.value.toLowerCase();
            const baris = table.querySelectorAll('tbody tr');
            baris.forEach(tr => {
                tr.style.display = tr.textContent.toLowerCase().includes(kata) ? '' : 'none';
            });
        });
    }

    pasangFilterTabel('searchReservasi', 'tabelReservasi');
    pasangFilterTabel('searchTamu', 'tabelTamu');
</script>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index():
    active_tab = request.args.get("tab", "reservasi")
    daftar_tipe = service.ambil_semua_tipe_kamar()
    daftar_kamar = service.ambil_semua_kamar()
    daftar_tamu = service.ambil_semua_tamu()
    daftar_reservasi = service.ambil_semua_reservasi()

    # Rekap pendapatan berdasarkan tipe kamar (untuk grafik dan header)
    kamar_ke_tipe = {k.id_kamar: k.id_tipe for k in daftar_kamar}
    pendapatan_map = {t.id_tipe: 0.0 for t in daftar_tipe}
    transaksi_map = {t.id_tipe: 0 for t in daftar_tipe}

    for r in daftar_reservasi:
        if r.status_reservasi in ("Check-In", "Check-Out"):
            id_t = kamar_ke_tipe.get(r.id_kamar)
            if id_t in pendapatan_map:
                pendapatan_map[id_t] += float(r.total_bayar)
                transaksi_map[id_t] += 1

    chart_labels = [t.nama_tipe for t in daftar_tipe]
    chart_values = [pendapatan_map[t.id_tipe] for t in daftar_tipe]
    chart_counts = [transaksi_map[t.id_tipe] for t in daftar_tipe]
    total_pendapatan = sum(chart_values)

    return render_template_string(
        HTML_TEMPLATE,
        active_tab=active_tab,
        daftar_tipe=daftar_tipe,
        daftar_kamar=daftar_kamar,
        daftar_tamu=daftar_tamu,
        daftar_reservasi=daftar_reservasi,
        chart_labels=chart_labels,
        chart_values=chart_values,
        chart_counts=chart_counts,
        total_pendapatan=total_pendapatan
    )


# --- ROUTES TIPE KAMAR ---
@app.route("/tipe/tambah", methods=["POST"])
def tambah_tipe():
    sukses, pesan = service.tambah_tipe_kamar(
        request.form.get("nama_tipe", "").strip(),
        float(request.form.get("harga_per_malam", 0)),
        int(request.form.get("kapasitas_maksimal", 0))
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="kamar"))


@app.route("/tipe/edit/<int:id_tipe>", methods=["POST"])
def edit_tipe(id_tipe):
    sukses, pesan = service.edit_tipe_kamar(
        id_tipe,
        request.form.get("nama_tipe", "").strip(),
        float(request.form.get("harga_per_malam", 0)),
        int(request.form.get("kapasitas_maksimal", 0))
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="kamar"))


@app.route("/tipe/hapus/<int:id_tipe>", methods=["POST"])
def hapus_tipe(id_tipe):
    sukses, pesan = service.hapus_tipe_kamar(id_tipe)
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="kamar"))


# --- ROUTES UNIT KAMAR ---
@app.route("/kamar/tambah", methods=["POST"])
def tambah_kamar():
    sukses, pesan = service.tambah_kamar(
        request.form.get("nomor_kamar", "").strip(),
        int(request.form.get("lantai", 1)),
        int(request.form.get("id_tipe", 1))
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="kamar"))


@app.route("/kamar/edit/<int:id_kamar>", methods=["POST"])
def edit_kamar(id_kamar):
    sukses, pesan = service.edit_kamar(
        id_kamar,
        request.form.get("nomor_kamar", "").strip(),
        int(request.form.get("lantai", 1)),
        int(request.form.get("id_tipe", 1)),
        request.form.get("status_kamar", "Tersedia")
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="kamar"))


@app.route("/kamar/hapus/<int:id_kamar>", methods=["POST"])
def hapus_kamar(id_kamar):
    sukses, pesan = service.hapus_kamar(id_kamar)
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="kamar"))


# --- ROUTES TAMU & KONTAK ---
@app.route("/tamu/tambah", methods=["POST"])
def tambah_tamu():
    daftar_kontak = []
    if request.form.get("telp1", "").strip():
        daftar_kontak.append((request.form.get("telp1").strip(), request.form.get("ket1", "Utama")))
    if request.form.get("telp2", "").strip():
        daftar_kontak.append((request.form.get("telp2").strip(), request.form.get("ket2", "Kontak Darurat")))

    sukses, pesan = service.registrasi_tamu_baru(
        request.form.get("no_identitas", "").strip(),
        request.form.get("nama_tamu", "").strip(),
        request.form.get("email", "").strip(),
        daftar_kontak
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="tamu"))


@app.route("/tamu/edit/<int:id_tamu>", methods=["POST"])
def edit_tamu(id_tamu):
    sukses, pesan = service.edit_tamu(
        id_tamu,
        request.form.get("no_identitas", "").strip(),
        request.form.get("nama_tamu", "").strip(),
        request.form.get("email", "").strip()
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="tamu"))


@app.route("/tamu/hapus/<int:id_tamu>", methods=["POST"])
def hapus_tamu(id_tamu):
    sukses, pesan = service.hapus_tamu_lengkap(id_tamu)
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="tamu"))


@app.route("/telepon/tambah", methods=["POST"])
def tambah_telepon():
    sukses, pesan = service.tambah_kontak_tamu(
        int(request.form.get("id_tamu")),
        request.form.get("no_telp", "").strip(),
        request.form.get("keterangan", "Utama")
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="tamu"))


@app.route("/telepon/hapus", methods=["POST"])
def hapus_telepon():
    sukses, pesan = service.hapus_kontak_tamu(
        int(request.form.get("id_tamu")),
        request.form.get("no_telp", "").strip()
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="tamu"))


# --- ROUTES RESERVASI ---
@app.route("/reservasi/tambah", methods=["POST"])
def tambah_reservasi():
    sukses, pesan = service.buat_reservasi_uow(
        int(request.form.get("id_tamu")),
        int(request.form.get("id_kamar")),
        request.form.get("tgl_checkin", "").strip(),
        request.form.get("tgl_checkout", "").strip(),
        request.form.get("status_awal", "Check-In")
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="reservasi"))


@app.route("/reservasi/status/<int:id_reservasi>/<string:status_baru>", methods=["POST"])
def ubah_status(id_reservasi, status_baru):
    sukses, pesan = service.ubah_status_reservasi(id_reservasi, status_baru)
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="reservasi"))


@app.route("/reservasi/edit/<int:id_reservasi>", methods=["POST"])
def edit_reservasi(id_reservasi):
    sukses, pesan = service.edit_reservasi_uow(
        id_reservasi,
        int(request.form.get("id_tamu")),
        int(request.form.get("id_kamar")),
        request.form.get("tgl_checkin", "").strip(),
        request.form.get("tgl_checkout", "").strip(),
        request.form.get("status_reservasi", "Check-In")
    )
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="reservasi"))


@app.route("/reservasi/hapus/<int:id_reservasi>", methods=["POST"])
def hapus_reservasi(id_reservasi):
    sukses, pesan = service.hapus_reservasi(id_reservasi)
    flash(format_pesan_ui(pesan), "success" if sukses else "danger")
    return redirect(url_for("index", tab="reservasi"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)