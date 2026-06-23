"""
=============================================================================
  Windows Start Menu Clone — Grafika Komputer
  Dibuat dengan Pygame menggunakan primitive graphics murni (tanpa GUI library)
  Semua elemen digambar manual: rectangle, circle, line, text
=============================================================================
"""

import pygame
import sys
import math
import time

# ---------------------------------------------------------------------------
# INISIALISASI PYGAME
# ---------------------------------------------------------------------------
pygame.init()

# ---------------------------------------------------------------------------
# KONSTANTA GLOBAL
# ---------------------------------------------------------------------------
SCREEN_W, SCREEN_H = 900, 600
FPS = 60

# Palet warna — tema dark mode Windows 11 style
C_BG            = (15,  15,  25)      # Latar belakang layar utama (desktop)
C_PANEL_BASE    = (28,  28,  40)      # Panel Start Menu utama
C_PANEL_DARK    = (20,  20,  30)      # Panel bagian bawah (user/power)
C_ACCENT        = (99, 141, 230)      # Biru aksen Windows
C_ACCENT_HOVER  = (120, 160, 255)     # Aksen saat hover
C_ACCENT_DARK   = (60,  90, 180)      # Aksen gelap (bayangan)
C_TEXT_PRIMARY  = (240, 240, 250)     # Teks utama putih
C_TEXT_SECONDARY= (160, 160, 185)     # Teks sekunder abu-abu
C_HOVER_FILL    = (255, 255, 255, 18) # Overlay hover (semi transparan)
C_SEARCH_BG     = (40,  40,  58)      # Background search bar
C_SEARCH_BORDER = (70,  70,  95)      # Border search bar
C_ICON_SHADOW   = (0,   0,   0,  60) # Shadow ikon
C_SEPARATOR     = (50,  50,  70)      # Garis pemisah
C_POPUP_BG      = (35,  35,  52)      # Background popup
C_POPUP_BORDER  = (99, 141, 230)      # Border popup
C_STATUS_BAR    = (10,  10,  18)      # Taskbar bawah
C_POWER_RED     = (220,  72,  72)     # Merah tombol power
C_POWER_HOVER   = (240, 100, 100)     # Merah hover power

# Dimensi panel
PANEL_W  = 380
PANEL_H  = 520
PANEL_X  = 30
PANEL_Y  = (SCREEN_H - PANEL_H) // 2

# Grid ikon aplikasi
ICON_SIZE    = 64
ICON_COLS    = 4
ICON_ROWS    = 2
GRID_PADDING = 18
GRID_X       = PANEL_X + 20
GRID_Y       = PANEL_Y + 130   # Di bawah search bar

# Radius sudut rounded corner
RADIUS_PANEL  = 16
RADIUS_ICON   = 14
RADIUS_SEARCH = 10
RADIUS_BTN    = 8

# ---------------------------------------------------------------------------
# FUNGSI UTILITAS GRAFIKA
# ---------------------------------------------------------------------------

def draw_rounded_rect(surface, color, rect, radius, alpha=255):
    """Menggambar persegi panjang dengan sudut membulat menggunakan primitive circle+rect."""
    x, y, w, h = rect
    r = min(radius, w // 2, h // 2)

    # Buat surface sementara agar bisa mendukung alpha
    tmp = pygame.Surface((w, h), pygame.SRCALPHA)
    col = (*color[:3], alpha) if len(color) == 3 else color

    # Badan utama (cross + rect tengah)
    pygame.draw.rect(tmp, col, (r, 0, w - 2 * r, h))
    pygame.draw.rect(tmp, col, (0, r, w, h - 2 * r))

    # Empat sudut lingkaran
    pygame.draw.circle(tmp, col, (r,     r),     r)
    pygame.draw.circle(tmp, col, (w - r, r),     r)
    pygame.draw.circle(tmp, col, (r,     h - r), r)
    pygame.draw.circle(tmp, col, (w - r, h - r), r)

    surface.blit(tmp, (x, y))


def draw_shadow(surface, rect, radius=16, offset=6, blur_steps=4):
    """Mensimulasikan drop shadow dengan beberapa layer semi-transparan."""
    x, y, w, h = rect
    for i in range(blur_steps, 0, -1):
        alpha = 12 * i
        shadow_rect = (x + offset - i, y + offset - i,
                       w + 2 * i,      h + 2 * i)
        draw_rounded_rect(surface, (0, 0, 0), shadow_rect, radius + i, alpha)


def draw_text_centered(surface, text, font, color, cx, cy):
    """Menggambar teks terpusat di koordinat (cx, cy)."""
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(cx, cy))
    surface.blit(rendered, rect)


def lerp_color(c1, c2, t):
    """Interpolasi linear antara dua warna untuk animasi halus."""
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def ease_out_cubic(t):
    """Fungsi easing untuk animasi lebih natural."""
    return 1 - (1 - t) ** 3


# ---------------------------------------------------------------------------
# CLASS: SearchBar
# ---------------------------------------------------------------------------

class SearchBar:
    """
    Komponen search bar di bagian atas Start Menu.
    Digambar manual dengan rounded rect, ikon kaca pembesar, dan placeholder text.
    """

    def __init__(self, x, y, w, h):
        self.rect   = pygame.Rect(x, y, w, h)
        self.active = False          # Apakah sedang di-klik/fokus
        self.text   = ""             # Teks yang diketik user
        self.placeholder = "Search for apps, settings, files..."
        self.cursor_blink   = 0.0   # Timer kedip kursor
        self.cursor_visible = True

        # Font
        self.font_main  = pygame.font.SysFont("segoeui", 15)
        self.font_icon  = pygame.font.SysFont("segoeui", 16)

    def handle_event(self, event):
        """Tangani event klik dan input keyboard."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key != pygame.K_RETURN and event.key != pygame.K_ESCAPE:
                if len(self.text) < 40:
                    self.text += event.unicode

    def update(self, dt):
        """Update kedip kursor."""
        self.cursor_blink += dt
        if self.cursor_blink >= 0.5:
            self.cursor_blink    = 0.0
            self.cursor_visible  = not self.cursor_visible

    def draw(self, surface):
        """Gambar search bar lengkap dengan border dan ikon."""
        x, y, w, h = self.rect

        # Background search bar
        border_col = C_ACCENT if self.active else C_SEARCH_BORDER
        draw_rounded_rect(surface, C_SEARCH_BG, (x, y, w, h), RADIUS_SEARCH)

        # Border — digambar sebagai outline tipis
        draw_rounded_rect(surface, border_col, (x - 1, y - 1, w + 2, h + 2),
                          RADIUS_SEARCH + 1, 0)   # ghost trick: draw behind then cover
        draw_rounded_rect(surface, C_SEARCH_BG, (x, y, w, h), RADIUS_SEARCH)

        # Ikon kaca pembesar (manual dengan circle + line)
        icon_cx, icon_cy = x + 22, y + h // 2
        pygame.draw.circle(surface, C_TEXT_SECONDARY, (icon_cx, icon_cy), 8, 2)
        pygame.draw.line(surface, C_TEXT_SECONDARY,
                         (icon_cx + 6, icon_cy + 6), (icon_cx + 11, icon_cy + 11), 2)

        # Teks atau placeholder
        text_x = x + 42
        text_y = y + h // 2
        display = self.text if self.text else self.placeholder
        col     = C_TEXT_PRIMARY if self.text else C_TEXT_SECONDARY
        txt_surf = self.font_main.render(display, True, col)
        surface.blit(txt_surf, txt_surf.get_rect(midleft=(text_x, text_y)))

        # Kursor teks
        if self.active and self.cursor_visible and self.text:
            cw = self.font_main.size(self.text)[0]
            cx = text_x + cw + 2
            pygame.draw.line(surface, C_TEXT_PRIMARY,
                             (cx, y + 8), (cx, y + h - 8), 2)


# ---------------------------------------------------------------------------
# CLASS: AppIcon
# ---------------------------------------------------------------------------

class AppIcon:
    """
    Ikon aplikasi yang digambar manual.
    Setiap ikon punya warna, simbol (bentuk primitif), dan nama.
    Mendukung efek hover dengan animasi warna.
    """

    # Definisi 8+ aplikasi: (nama, warna_utama, warna_sekunder, tipe_simbol)
    APP_DEFS = [
        ("File Explorer",  (255, 180,  40),  (200, 130,  20),  "folder"),
        ("Settings",       ( 99, 141, 230),  ( 60,  90, 180),  "gear"),
        ("Browser",        ( 72, 199, 142),  ( 30, 150, 100),  "globe"),
        ("Mail",           (240, 100, 100),  (180,  50,  50),  "mail"),
        ("Calculator",     (130, 100, 230),  ( 90,  60, 180),  "calc"),
        ("Camera",         ( 80, 180, 220),  ( 40, 130, 170),  "camera"),
        ("Music",          (230,  80, 170),  (180,  40, 130),  "music"),
        ("Terminal",       ( 40, 200, 120),  ( 20, 140,  80),  "term"),
        ("Maps",           (255, 140,  60),  (200, 100,  20),  "map"),
        ("Clock",          (160, 200, 255),  (100, 150, 220),  "clock"),
        ("Gallery",        (255, 200,  80),  (200, 150,  30),  "gallery"),
        ("Store",          (120, 220, 180),  ( 60, 160, 120),  "store"),
    ]

    def __init__(self, index, col, row, base_x, base_y):
        if index >= len(self.APP_DEFS):
            return
        info = self.APP_DEFS[index]
        self.name      = info[0]
        self.color1    = info[1]
        self.color2    = info[2]
        self.symbol    = info[3]
        self.index     = index

        # Posisi
        cell_w = (PANEL_W - 40) // ICON_COLS
        cell_h = ICON_SIZE + 36
        self.cx = base_x + col * cell_w + cell_w // 2
        self.cy = base_y + row * cell_h + ICON_SIZE // 2

        self.rect = pygame.Rect(self.cx - ICON_SIZE // 2,
                                self.cy - ICON_SIZE // 2,
                                ICON_SIZE, ICON_SIZE)
        self.label_y  = self.cy + ICON_SIZE // 2 + 12

        # State animasi hover
        self.hover    = False
        self.hover_t  = 0.0   # 0.0 – 1.0

        self.font_label = pygame.font.SysFont("segoeui", 11)

    def update(self, dt, mouse_pos):
        """Update animasi hover (interpolasi halus)."""
        target        = 1.0 if self.rect.collidepoint(mouse_pos) else 0.0
        speed         = 8.0
        self.hover_t += (target - self.hover_t) * speed * dt
        self.hover_t  = max(0.0, min(1.0, self.hover_t))
        self.hover    = target > 0.1

    def draw(self, surface):
        """Gambar ikon dengan shadow, gradien simulasi, dan simbol."""
        s = self.rect
        t = ease_out_cubic(self.hover_t)

        # ── Shadow ──
        shadow_offset = int(2 + 4 * t)
        draw_rounded_rect(surface, (0, 0, 0),
                          (s.x + shadow_offset, s.y + shadow_offset,
                           s.w, s.h),
                          RADIUS_ICON, int(80 * (1 - t * 0.3)))

        # ── Ukuran ikon sedikit membesar saat hover (scale simulasi) ──
        scale = 1 + 0.06 * t
        sw = int(ICON_SIZE * scale)
        sh = int(ICON_SIZE * scale)
        sx = self.cx - sw // 2
        sy = self.cy - sh // 2

        # ── Warna ikon (interpolasi ke lebih terang saat hover) ──
        bright = (min(255, self.color1[0] + 30),
                  min(255, self.color1[1] + 30),
                  min(255, self.color1[2] + 30))
        fill_col = lerp_color(self.color1, bright, t)

        draw_rounded_rect(surface, fill_col, (sx, sy, sw, sh), RADIUS_ICON)

        # ── Gradien simulasi (rect putih semi-transparan di atas) ──
        highlight = pygame.Surface((sw, sh // 2), pygame.SRCALPHA)
        pygame.draw.rect(highlight, (255, 255, 255, 30), (0, 0, sw, sh // 2),
                         border_radius=RADIUS_ICON)
        surface.blit(highlight, (sx, sy))

        # ── Gambar simbol di dalam ikon ──
        self._draw_symbol(surface, self.cx, self.cy, sw)

        # ── Label nama aplikasi ──
        label_alpha = int(255 * (0.7 + 0.3 * t))
        name_col    = (int(C_TEXT_PRIMARY[0] * label_alpha / 255),
                       int(C_TEXT_PRIMARY[1] * label_alpha / 255),
                       int(C_TEXT_PRIMARY[2] * label_alpha / 255))
        # Potong nama jika terlalu panjang
        name = self.name if len(self.name) <= 10 else self.name[:9] + "…"
        draw_text_centered(surface, name, self.font_label, name_col,
                           self.cx, self.label_y)

    def _draw_symbol(self, surface, cx, cy, size):
        """Gambar simbol ikon secara manual sesuai tipenya."""
        s  = self.symbol
        sc = size / ICON_SIZE   # Skala relatif
        col = (255, 255, 255)
        lw  = max(2, int(2 * sc))

        if s == "folder":
            # Folder: trapesoid atas + rect bawah
            tab_pts = [(cx - 18*sc, cy - 4*sc), (cx - 10*sc, cy - 4*sc),
                       (cx -  6*sc, cy - 10*sc),(cx - 18*sc, cy - 10*sc)]
            pygame.draw.polygon(surface, col, tab_pts)
            pygame.draw.rect(surface, col,
                             pygame.Rect(cx - 18*sc, cy - 4*sc, 36*sc, 22*sc),
                             border_radius=3)

        elif s == "gear":
            # Roda gigi: lingkaran tengah + 6 gigi
            pygame.draw.circle(surface, col, (int(cx), int(cy)), int(10*sc), lw)
            pygame.draw.circle(surface, col, (int(cx), int(cy)), int(4*sc))
            for i in range(6):
                angle  = math.radians(i * 60)
                ox, oy = math.cos(angle), math.sin(angle)
                x1 = cx + ox * 9 * sc
                y1 = cy + oy * 9 * sc
                x2 = cx + ox * 15 * sc
                y2 = cy + oy * 15 * sc
                pygame.draw.line(surface, col,
                                 (int(x1), int(y1)), (int(x2), int(y2)), lw + 1)

        elif s == "globe":
            # Bola: lingkaran + garis lintang + bujur
            r = int(14 * sc)
            pygame.draw.circle(surface, col, (int(cx), int(cy)), r, lw)
            pygame.draw.ellipse(surface, col,
                                pygame.Rect(int(cx - r * 0.5), int(cy - r),
                                            int(r), int(r * 2)), lw)
            pygame.draw.line(surface, col,
                             (int(cx - r), int(cy)), (int(cx + r), int(cy)), lw)
            pygame.draw.line(surface, col,
                             (int(cx), int(cy - r)), (int(cx), int(cy + r)), lw)

        elif s == "mail":
            # Amplop
            r = pygame.Rect(int(cx - 18*sc), int(cy - 12*sc),
                            int(36*sc), int(24*sc))
            pygame.draw.rect(surface, col, r, lw, border_radius=3)
            pts = [(r.left, r.top), (int(cx), int(cy + 2*sc)), (r.right, r.top)]
            pygame.draw.lines(surface, col, False, pts, lw)

        elif s == "calc":
            # Kalkulator: rect + tombol-tombol
            pygame.draw.rect(surface, col,
                             pygame.Rect(int(cx - 13*sc), int(cy - 16*sc),
                                         int(26*sc), int(32*sc)), lw, border_radius=3)
            pygame.draw.rect(surface, col,
                             pygame.Rect(int(cx - 10*sc), int(cy - 13*sc),
                                         int(20*sc), int(8*sc)), border_radius=2)
            for r in range(2):
                for c in range(3):
                    pygame.draw.rect(surface, col,
                                     pygame.Rect(int(cx - 10*sc + c * 8*sc),
                                                 int(cy  - 1*sc + r * 8*sc),
                                                 int(5*sc), int(5*sc)))

        elif s == "camera":
            # Kamera: bodi + lensa lingkaran
            pygame.draw.rect(surface, col,
                             pygame.Rect(int(cx - 16*sc), int(cy - 10*sc),
                                         int(32*sc), int(22*sc)), lw, border_radius=4)
            pygame.draw.rect(surface, col,
                             pygame.Rect(int(cx - 10*sc), int(cy - 16*sc),
                                         int(8*sc), int(6*sc)))
            pygame.draw.circle(surface, col, (int(cx), int(cy + 1*sc)), int(8*sc), lw)
            pygame.draw.circle(surface, col, (int(cx), int(cy + 1*sc)), int(4*sc))

        elif s == "music":
            # Not musik: lingkaran + garis vertikal
            pygame.draw.circle(surface, col,
                               (int(cx - 8*sc), int(cy + 8*sc)), int(5*sc))
            pygame.draw.circle(surface, col,
                               (int(cx + 6*sc), int(cy + 4*sc)), int(5*sc))
            pygame.draw.line(surface, col,
                             (int(cx - 3*sc), int(cy + 8*sc)),
                             (int(cx - 3*sc), int(cy - 8*sc)), lw)
            pygame.draw.line(surface, col,
                             (int(cx + 11*sc), int(cy + 4*sc)),
                             (int(cx + 11*sc), int(cy - 12*sc)), lw)
            pygame.draw.line(surface, col,
                             (int(cx - 3*sc), int(cy - 8*sc)),
                             (int(cx + 11*sc), int(cy - 12*sc)), lw)

        elif s == "term":
            # Terminal: > prompt + garis kode
            font = pygame.font.SysFont("couriernew", int(13 * sc), bold=True)
            t1 = font.render(">_", True, col)
            surface.blit(t1, t1.get_rect(center=(int(cx - 2), int(cy - 2))))
            pygame.draw.line(surface, col,
                             (int(cx - 14*sc), int(cy + 10*sc)),
                             (int(cx + 5*sc),  int(cy + 10*sc)), lw)

        elif s == "map":
            # Peta: pin lokasi
            r = int(10 * sc)
            pygame.draw.circle(surface, col, (int(cx), int(cy - 5*sc)), r, lw)
            pygame.draw.circle(surface, col, (int(cx), int(cy - 5*sc)), int(4*sc))
            pts = [(cx - r*0.7, cy - 5*sc + r*0.7),
                   (cx, cy + 14*sc),
                   (cx + r*0.7, cy - 5*sc + r*0.7)]
            pygame.draw.polygon(surface, col, [(int(p[0]), int(p[1])) for p in pts])

        elif s == "clock":
            # Jam: lingkaran + jarum
            r = int(13 * sc)
            pygame.draw.circle(surface, col, (int(cx), int(cy)), r, lw)
            pygame.draw.line(surface, col,
                             (int(cx), int(cy)),
                             (int(cx), int(cy - 9*sc)), lw + 1)
            pygame.draw.line(surface, col,
                             (int(cx), int(cy)),
                             (int(cx + 7*sc), int(cy + 4*sc)), lw)

        elif s == "gallery":
            # Galeri: bingkai + gunung
            pygame.draw.rect(surface, col,
                             pygame.Rect(int(cx - 15*sc), int(cy - 12*sc),
                                         int(30*sc), int(24*sc)), lw, border_radius=3)
            pts = [(cx - 12*sc, cy + 8*sc), (cx - 2*sc, cy - 2*sc),
                   (cx + 8*sc, cy + 8*sc)]
            pygame.draw.polygon(surface, col,
                                [(int(p[0]), int(p[1])) for p in pts])
            pygame.draw.circle(surface, col, (int(cx + 8*sc), int(cy - 5*sc)), int(4*sc))

        elif s == "store":
            # Toko: tas belanja
            pygame.draw.rect(surface, col,
                             pygame.Rect(int(cx - 12*sc), int(cy - 6*sc),
                                         int(24*sc), int(18*sc)), lw, border_radius=3)
            pygame.draw.arc(surface, col,
                            pygame.Rect(int(cx - 8*sc), int(cy - 16*sc),
                                        int(16*sc), int(16*sc)),
                            0, math.pi, lw)


# ---------------------------------------------------------------------------
# CLASS: PowerButton
# ---------------------------------------------------------------------------

class PowerButton:
    """
    Tombol Power di pojok kanan bawah panel.
    Digambar manual dengan lingkaran + simbol power.
    """

    def __init__(self, x, y, r=22):
        self.cx, self.cy = x, y
        self.r     = r
        self.rect  = pygame.Rect(x - r, y - r, r * 2, r * 2)
        self.hover_t = 0.0
        self.font    = pygame.font.SysFont("segoeui", 11)

    def update(self, dt, mouse_pos):
        target     = 1.0 if self.rect.collidepoint(mouse_pos) else 0.0
        self.hover_t += (target - self.hover_t) * 8 * dt
        self.hover_t  = max(0.0, min(1.0, self.hover_t))

    def draw(self, surface):
        t   = ease_out_cubic(self.hover_t)
        col = lerp_color(C_POWER_RED, C_POWER_HOVER, t)

        # Lingkaran latar tombol
        alpha = int(60 + 80 * t)
        pygame.draw.circle(surface, col, (self.cx, self.cy), self.r, 0)

        # Shadow
        pygame.draw.circle(surface, (0, 0, 0), (self.cx + 2, self.cy + 2),
                           self.r, 0)
        pygame.draw.circle(surface, col, (self.cx, self.cy), self.r, 0)

        # Simbol power: lingkaran arc + garis vertikal
        pygame.draw.arc(surface, (255, 255, 255),
                        pygame.Rect(self.cx - 10, self.cy - 11, 20, 20),
                        math.radians(45), math.radians(315), 2)
        pygame.draw.line(surface, (255, 255, 255),
                         (self.cx, self.cy - 12), (self.cx, self.cy - 5), 2)

        # Label
        lbl = self.font.render("Power", True, lerp_color(C_TEXT_SECONDARY,
                                                          C_TEXT_PRIMARY, t))
        surface.blit(lbl, lbl.get_rect(center=(self.cx, self.cy + self.r + 10)))

    def is_clicked(self, mouse_pos):
        dx = mouse_pos[0] - self.cx
        dy = mouse_pos[1] - self.cy
        return dx * dx + dy * dy <= self.r * self.r


# ---------------------------------------------------------------------------
# CLASS: UserProfile
# ---------------------------------------------------------------------------

class UserProfile:
    """
    Bagian profil pengguna di bawah panel.
    Digambar manual dengan avatar lingkaran + nama.
    """

    def __init__(self, x, y):
        self.x, self.y  = x, y
        self.name        = "Kelompok Nyeni"
        self.status      = "Administrator"
        self.hover_t     = 0.0
        self.rect        = pygame.Rect(x - 5, y - 28, 200, 56)

        self.font_name   = pygame.font.SysFont("segoeui", 14, bold=True)
        self.font_status = pygame.font.SysFont("segoeui", 11)

    def update(self, dt, mouse_pos):
        target     = 1.0 if self.rect.collidepoint(mouse_pos) else 0.0
        self.hover_t += (target - self.hover_t) * 8 * dt
        self.hover_t  = max(0.0, min(1.0, self.hover_t))

    def draw(self, surface):
        t = ease_out_cubic(self.hover_t)

        # Highlight hover
        if t > 0.05:
            draw_rounded_rect(surface, C_ACCENT, self.rect, 10, int(30 * t))

        # Avatar lingkaran
        av_cx, av_cy = self.x + 22, self.y
        pygame.draw.circle(surface, C_ACCENT, (av_cx, av_cy), 22)

        # Inisial di dalam avatar
        font_av = pygame.font.SysFont("segoeui", 16, bold=True)
        initials = "".join(w[0] for w in self.name.split()[:2])
        draw_text_centered(surface, initials, font_av, C_TEXT_PRIMARY, av_cx, av_cy)

        # Online indicator
        pygame.draw.circle(surface, (72, 199, 142), (av_cx + 15, av_cy + 15), 6)
        pygame.draw.circle(surface, C_PANEL_DARK,   (av_cx + 15, av_cy + 15), 4)
        pygame.draw.circle(surface, (72, 199, 142), (av_cx + 15, av_cy + 15), 3)

        # Teks nama & status
        name_col   = lerp_color(C_TEXT_PRIMARY, C_ACCENT_HOVER, t)
        status_col = C_TEXT_SECONDARY
        name_surf  = self.font_name.render(self.name, True, name_col)
        stat_surf  = self.font_status.render(self.status, True, status_col)
        surface.blit(name_surf, (self.x + 52, self.y - 12))
        surface.blit(stat_surf, (self.x + 52, self.y + 6))


# ---------------------------------------------------------------------------
# CLASS: PopupDialog
# ---------------------------------------------------------------------------

class PopupDialog:
    """
    Popup sederhana untuk konfirmasi Shut Down.
    Muncul di tengah layar, digambar manual.
    """

    def __init__(self):
        self.visible  = False
        self.alpha    = 0.0      # Untuk animasi fade-in
        w, h          = 320, 180
        self.rect     = pygame.Rect((SCREEN_W - w) // 2,
                                    (SCREEN_H - h) // 2, w, h)

        # Tombol di dalam popup
        bw = 110
        bh = 38
        mid_x = self.rect.centerx
        mid_y = self.rect.bottom - 55
        self.btn_yes  = pygame.Rect(mid_x - bw - 10, mid_y, bw, bh)
        self.btn_no   = pygame.Rect(mid_x + 10,       mid_y, bw, bh)

        self.hover_yes = False
        self.hover_no  = False

        self.font_title = pygame.font.SysFont("segoeui", 17, bold=True)
        self.font_sub   = pygame.font.SysFont("segoeui", 13)
        self.font_btn   = pygame.font.SysFont("segoeui", 14)

    def show(self):
        self.visible = True
        self.alpha   = 0.0

    def hide(self):
        self.visible = False
        self.alpha   = 0.0

    def update(self, dt, mouse_pos):
        if not self.visible:
            return
        # Fade in
        self.alpha = min(1.0, self.alpha + dt * 5)
        self.hover_yes = self.btn_yes.collidepoint(mouse_pos)
        self.hover_no  = self.btn_no.collidepoint(mouse_pos)

    def handle_click(self, pos):
        """Kembalikan True jika popup ditutup (yes/no)."""
        if not self.visible:
            return False
        if self.btn_yes.collidepoint(pos):
            pygame.quit()
            sys.exit()
        if self.btn_no.collidepoint(pos):
            self.hide()
            return True
        return False

    def draw(self, surface):
        if not self.visible:
            return
        a = ease_out_cubic(self.alpha)

        # Overlay gelap seluruh layar
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(120 * a)))
        surface.blit(overlay, (0, 0))

        # Panel popup
        r = self.rect
        draw_shadow(surface, (r.x, r.y, r.w, r.h), 16, 8, 5)
        draw_rounded_rect(surface, C_POPUP_BG, (r.x, r.y, r.w, r.h), 16)

        # Border aksen
        draw_rounded_rect(surface, C_POPUP_BORDER, (r.x, r.y, r.w, r.h), 16, 0)
        draw_rounded_rect(surface, C_POPUP_BG, (r.x + 2, r.y + 2,
                                                 r.w - 4, r.h - 4), 14)

        # Ikon power besar di tengah atas
        icon_cx, icon_cy = r.centerx, r.top + 45
        pygame.draw.circle(surface, C_POWER_RED,
                           (icon_cx, icon_cy), 22, 0)
        pygame.draw.arc(surface, (255, 255, 255),
                        pygame.Rect(icon_cx - 11, icon_cy - 12, 22, 22),
                        math.radians(45), math.radians(315), 2)
        pygame.draw.line(surface, (255, 255, 255),
                         (icon_cx, icon_cy - 13), (icon_cx, icon_cy - 6), 2)

        # Teks
        draw_text_centered(surface, "Shut Down?", self.font_title,
                           C_TEXT_PRIMARY, r.centerx, r.top + 85)
        draw_text_centered(surface, "Your work will be saved automatically.",
                           self.font_sub, C_TEXT_SECONDARY, r.centerx, r.top + 108)

        # Tombol Yes
        yes_col = lerp_color(C_POWER_RED, C_POWER_HOVER, 1.0 if self.hover_yes else 0.0)
        draw_rounded_rect(surface, yes_col, self.btn_yes, RADIUS_BTN)
        draw_text_centered(surface, "Shut Down", self.font_btn, C_TEXT_PRIMARY,
                           self.btn_yes.centerx, self.btn_yes.centery)

        # Tombol No
        no_col = lerp_color(C_SEARCH_BG, C_SEARCH_BORDER, 1.0 if self.hover_no else 0.0)
        draw_rounded_rect(surface, no_col, self.btn_no, RADIUS_BTN)
        pygame.draw.rect(surface, C_SEARCH_BORDER, self.btn_no,
                         1, border_radius=RADIUS_BTN)
        draw_text_centered(surface, "Cancel", self.font_btn, C_TEXT_PRIMARY,
                           self.btn_no.centerx, self.btn_no.centery)


# ---------------------------------------------------------------------------
# CLASS: StartMenu (Komponen utama)
# ---------------------------------------------------------------------------

class StartMenu:
    """
    Panel Start Menu utama.
    Mengelola semua komponen: SearchBar, AppIcon[], UserProfile, PowerButton.
    Mendukung animasi fade-in ketika muncul (SPACE).
    """

    def __init__(self):
        # Status terbuka/tertutup & animasi
        self.is_open   = False
        self.alpha     = 0.0       # 0.0 = tersembunyi, 1.0 = penuh muncul
        self.slide_y   = 30        # Animasi geser ke atas saat muncul

        # Ukuran & posisi panel
        self.panel_rect = pygame.Rect(PANEL_X, PANEL_Y, PANEL_W, PANEL_H)

        # Komponen dalam panel
        sb_x = PANEL_X + 16
        sb_y = PANEL_Y + 18
        sb_w = PANEL_W - 32
        sb_h = 40
        self.search_bar = SearchBar(sb_x, sb_y, sb_w, sb_h)

        # Grid ikon — 4 kolom × 3 baris = 12 ikon
        self.icons = []
        for i in range(12):
            col = i % ICON_COLS
            row = i // ICON_COLS
            icon = AppIcon(i, col, row, GRID_X, GRID_Y)
            self.icons.append(icon)

        # Profil pengguna
        self.user_profile = UserProfile(PANEL_X + 20,
                                        PANEL_Y + PANEL_H - 55)

        # Tombol power
        self.power_btn = PowerButton(PANEL_X + PANEL_W - 45,
                                     PANEL_Y + PANEL_H - 38)

        # Label status (nama app yang diklik)
        self.status_msg   = ""
        self.status_timer = 0.0

        # Font
        self.font_title  = pygame.font.SysFont("segoeui", 13, bold=True)
        self.font_status = pygame.font.SysFont("segoeui", 12)

    def toggle(self):
        """Buka atau tutup Start Menu."""
        self.is_open = not self.is_open
        if self.is_open:
            self.slide_y = 30   # Reset animasi geser

    def set_status(self, msg):
        """Set pesan status (nama app yang diklik)."""
        self.status_msg   = msg
        self.status_timer = 3.0

    def update(self, dt, mouse_pos):
        """Update animasi dan semua sub-komponen."""
        # ── Animasi fade-in / fade-out panel ──
        if self.is_open:
            self.alpha   = min(1.0, self.alpha + dt * 6)
            self.slide_y = max(0, self.slide_y - dt * 180)
        else:
            self.alpha   = max(0.0, self.alpha - dt * 8)
            self.slide_y = min(30, self.slide_y + dt * 200)

        if self.alpha <= 0:
            return

        # ── Update sub-komponen ──
        self.search_bar.update(dt)
        for icon in self.icons:
            icon.update(dt, mouse_pos)
        self.user_profile.update(dt, mouse_pos)
        self.power_btn.update(dt, mouse_pos)

        # ── Status timer ──
        if self.status_timer > 0:
            self.status_timer -= dt

    def handle_event(self, event, popup):
        """Tangani event keyboard dan klik mouse."""
        self.search_bar.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            for icon in self.icons:
                if icon.rect.collidepoint(pos):
                    self.set_status(f"Membuka  {icon.name}…")
                    return

            if self.power_btn.is_clicked(pos):
                popup.show()
                return

    def draw(self, surface):
        """Gambar panel Start Menu beserta semua elemen di dalamnya."""
        if self.alpha <= 0.01:
            return

        a        = ease_out_cubic(self.alpha)
        offset_y = int(self.slide_y)

        # ── Shadow panel ──
        draw_shadow(surface,
                    (self.panel_rect.x,      self.panel_rect.y + offset_y,
                     self.panel_rect.width,  self.panel_rect.height),
                    RADIUS_PANEL, 10, 5)

        # ── Badan panel utama ──
        draw_rounded_rect(surface, C_PANEL_BASE,
                          (self.panel_rect.x,      self.panel_rect.y + offset_y,
                           self.panel_rect.width,  self.panel_rect.height),
                          RADIUS_PANEL, int(255 * a))

        # ── Strip aksen tipis di sisi kiri ──
        pygame.draw.rect(surface, C_ACCENT,
                         (self.panel_rect.x + 2,
                          self.panel_rect.y + offset_y + RADIUS_PANEL,
                          3,
                          self.panel_rect.height - RADIUS_PANEL * 2))

        # ── Label judul "Pinned" ──
        label_y = PANEL_Y + offset_y + 75
        lbl = self.font_title.render("Pinned Apps", True, C_TEXT_SECONDARY)
        surface.blit(lbl, (PANEL_X + 20, label_y))

        # ── Garis separator ──
        pygame.draw.line(surface, C_SEPARATOR,
                         (PANEL_X + 16, label_y + 18),
                         (PANEL_X + PANEL_W - 16, label_y + 18), 1)

        # ── Search bar ──
        sb = self.search_bar
        # Geser sesuai offset animasi
        orig_y       = sb.rect.y
        sb.rect.y   += offset_y
        sb.draw(surface)
        sb.rect.y    = orig_y

        # ── Ikon aplikasi ──
        for icon in self.icons:
            orig_cy     = icon.cy
            orig_rect_y = icon.rect.y
            orig_label  = icon.label_y
            icon.cy       += offset_y
            icon.rect.y   += offset_y
            icon.label_y  += offset_y
            icon.draw(surface)
            icon.cy      = orig_cy
            icon.rect.y  = orig_rect_y
            icon.label_y = orig_label

        # ── Garis pemisah bagian bawah ──
        sep_y = PANEL_Y + PANEL_H - 80 + offset_y
        pygame.draw.line(surface, C_SEPARATOR,
                         (PANEL_X + 16, sep_y),
                         (PANEL_X + PANEL_W - 16, sep_y), 1)

        # ── Panel bawah (user + power) ──
        bottom_rect = (self.panel_rect.x,
                       self.panel_rect.y + self.panel_rect.height - 76 + offset_y,
                       self.panel_rect.width, 76)
        draw_rounded_rect(surface, C_PANEL_DARK, bottom_rect, RADIUS_PANEL, int(200 * a))

        # ── Profil & tombol power ──
        up = self.user_profile
        orig_y_u  = up.y
        up.y     += offset_y
        up.rect   = up.rect.move(0, offset_y)
        up.draw(surface)
        up.y      = orig_y_u
        up.rect   = up.rect.move(0, -offset_y)

        pb = self.power_btn
        orig_cy_p  = pb.cy
        orig_rect_p = pb.rect.copy()
        pb.cy      += offset_y
        pb.rect.y  += offset_y
        pb.draw(surface)
        pb.cy      = orig_cy_p
        pb.rect    = orig_rect_p


# ---------------------------------------------------------------------------
# CLASS: Taskbar
# ---------------------------------------------------------------------------

class Taskbar:
    """
    Taskbar bawah yang selalu terlihat.
    Berisi jam, tombol Start, dan ikon sistem.
    """

    def __init__(self):
        self.h         = 44
        self.rect      = pygame.Rect(0, SCREEN_H - self.h, SCREEN_W, self.h)
        self.start_rect = pygame.Rect(SCREEN_W // 2 - 22, SCREEN_H - self.h + 8,
                                      44, 28)
        self.hover_start = 0.0
        self.font_clock  = pygame.font.SysFont("segoeui", 13)
        self.font_icon   = pygame.font.SysFont("segoeui", 10)

    def update(self, dt, mouse_pos):
        target           = 1.0 if self.start_rect.collidepoint(mouse_pos) else 0.0
        self.hover_start += (target - self.hover_start) * 8 * dt
        self.hover_start  = max(0.0, min(1.0, self.hover_start))

    def draw(self, surface, menu_open):
        # Badan taskbar
        pygame.draw.rect(surface, C_STATUS_BAR, self.rect)
        pygame.draw.line(surface, C_SEPARATOR,
                         (0, self.rect.top), (SCREEN_W, self.rect.top), 1)

        # Tombol Start (Windows logo sederhana)
        t   = ease_out_cubic(self.hover_start)
        col = lerp_color(C_SEARCH_BG, C_ACCENT, t) if not menu_open else C_ACCENT
        draw_rounded_rect(surface, col, self.start_rect, 6)

        # Logo Windows: 4 kotak
        sx, sy = self.start_rect.centerx - 9, self.start_rect.centery - 7
        sq = 7
        gap = 2
        pygame.draw.rect(surface, (255, 255, 255), (sx,        sy,        sq, sq))
        pygame.draw.rect(surface, (255, 255, 255), (sx + sq + gap, sy,    sq, sq))
        pygame.draw.rect(surface, (255, 255, 255), (sx,        sy + sq + gap, sq, sq))
        pygame.draw.rect(surface, (255, 255, 255), (sx + sq + gap, sy + sq + gap, sq, sq))

        # Jam
        t_now = time.localtime()
        clock_str = f"{t_now.tm_hour:02d}:{t_now.tm_min:02d}"
        date_str  = f"{t_now.tm_mday}/{t_now.tm_mon}/{t_now.tm_year}"
        c_surf = self.font_clock.render(clock_str, True, C_TEXT_PRIMARY)
        d_surf = self.font_icon.render(date_str, True, C_TEXT_SECONDARY)
        surface.blit(c_surf, c_surf.get_rect(topright=(SCREEN_W - 14, self.rect.top + 6)))
        surface.blit(d_surf, d_surf.get_rect(topright=(SCREEN_W - 14, self.rect.top + 22)))

        # Ikon notifikasi (dot sederhana)
        for i, col in enumerate([(99, 141, 230), (72, 199, 142), (240, 100, 100)]):
            pygame.draw.circle(surface, col,
                               (SCREEN_W - 120 + i * 20, self.rect.centery), 4)

    def is_start_clicked(self, pos):
        return self.start_rect.collidepoint(pos)


# ---------------------------------------------------------------------------
# CLASS: Desktop (Background)
# ---------------------------------------------------------------------------

class Desktop:
    """
    Background desktop sederhana dengan wallpaper gradient dan jam besar.
    """

    def __init__(self):
        self.font_clock = pygame.font.SysFont("segoeui", 72, bold=True)
        self.font_date  = pygame.font.SysFont("segoeui", 20)
        self.font_hint  = pygame.font.SysFont("segoeui", 14)
        # Pre-render gradient background
        self.bg = self._make_gradient()

    def _make_gradient(self):
        """Buat surface gradient untuk background desktop."""
        surf = pygame.Surface((SCREEN_W, SCREEN_H))
        for y in range(SCREEN_H):
            t = y / SCREEN_H
            r = int(15 + 20 * t)
            g = int(15 + 10 * t)
            b = int(25 + 30 * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (SCREEN_W, y))
        # Beberapa titik cahaya latar
        for cx, cy, rad, col in [
            (200, 150, 200, (40, 60, 120)),
            (700, 400, 250, (30, 50, 100)),
            (850, 100, 150, (50, 30, 90)),
        ]:
            for i in range(rad, 0, -10):
                alpha = max(0, int(30 * (1 - i / rad)))
                s = pygame.Surface((i * 2, i * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*col, alpha), (i, i), i)
                surf.blit(s, (cx - i, cy - i))
        return surf

    def draw(self, surface, status_msg, status_timer):
        # Background gradient
        surface.blit(self.bg, (0, 0))

        # Jam besar di tengah-kanan
        t_now = time.localtime()
        clock_str = f"{t_now.tm_hour:02d}:{t_now.tm_min:02d}"
        days  = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
        months= ["Jan","Feb","Mar","Apr","Mei","Jun",
                 "Jul","Agu","Sep","Okt","Nov","Des"]
        date_str = (f"{days[t_now.tm_wday]}, "
                    f"{t_now.tm_mday} {months[t_now.tm_mon - 1]} "
                    f"{t_now.tm_year}")

        cx = SCREEN_W - 200
        cy = 120
        c_surf = self.font_clock.render(clock_str, True, (240, 240, 255))
        d_surf = self.font_date.render(date_str, True, C_TEXT_SECONDARY)
        surface.blit(c_surf, c_surf.get_rect(center=(cx, cy)))
        surface.blit(d_surf, d_surf.get_rect(center=(cx, cy + 52)))

        # Petunjuk kontrol
        hints = [
            "SPACE  –  Buka/Tutup Start Menu",
            "ESC     –  Keluar",
        ]
        for i, h in enumerate(hints):
            hs = self.font_hint.render(h, True, (80, 80, 110))
            surface.blit(hs, (SCREEN_W - 270, SCREEN_H - 130 + i * 22))

        # Pesan status aplikasi yang diklik
        if status_msg and status_timer > 0:
            a    = min(1.0, status_timer * 2)
            col  = (int(240 * a), int(240 * a), int(255 * a))
            ss   = self.font_hint.render(status_msg, True, col)
            bw, bh = ss.get_width() + 24, ss.get_height() + 12
            bx = (SCREEN_W - bw) // 2
            by = SCREEN_H - 140
            draw_rounded_rect(surface, C_PANEL_BASE, (bx, by, bw, bh), 8,
                              int(220 * a))
            surface.blit(ss, (bx + 12, by + 6))


# ---------------------------------------------------------------------------
# CLASS: App (Loop Utama)
# ---------------------------------------------------------------------------

class App:
    """
    Kelas utama yang mengelola game loop, event, update, dan draw.
    """

    def __init__(self):
        self.screen  = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Windows Start Menu Clone — Grafika Komputer")
        self.clock   = pygame.time.Clock()

        # Instansiasi komponen
        self.desktop    = Desktop()
        self.taskbar    = Taskbar()
        self.menu       = StartMenu()
        self.popup      = PopupDialog()

    def run(self):
        """Loop utama aplikasi."""
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()

            # ── Event Handling ──
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.popup.visible:
                            self.popup.hide()
                        elif self.menu.is_open:
                            self.menu.toggle()
                        else:
                            running = False

                    elif event.key == pygame.K_SPACE:
                        if not self.popup.visible:
                            self.menu.toggle()

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Popup tangani klik lebih dulu
                    if self.popup.visible:
                        self.popup.handle_click(event.pos)
                        continue

                    # Tombol Start di taskbar
                    if self.taskbar.is_start_clicked(event.pos):
                        self.menu.toggle()
                        continue

                    # Event untuk menu (ikon, power)
                    if self.menu.is_open:
                        self.menu.handle_event(event, self.popup)

                # Forward keyboard ke search bar (hanya saat menu terbuka)
                if self.menu.is_open and not self.popup.visible:
                    self.menu.handle_event(event, self.popup)

            # ── Update ──
            self.taskbar.update(dt, mouse_pos)
            self.menu.update(dt, mouse_pos)
            self.popup.update(dt, mouse_pos)

            # Sinkronkan status_msg ke desktop
            status_msg   = self.menu.status_msg   if self.menu.status_timer > 0 else ""
            status_timer = self.menu.status_timer

            # ── Draw ──
            self.desktop.draw(self.screen, status_msg, status_timer)
            self.taskbar.draw(self.screen, self.menu.is_open)
            self.menu.draw(self.screen)
            self.popup.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
        sys.exit()


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = App()
    app.run()