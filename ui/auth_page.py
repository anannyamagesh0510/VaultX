
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageFilter

from security.authentication import (
    create_vault,
    AuthenticationError,
    AuthenticationRateLimitedError,
    VaultAlreadyExistsError,
)

from security.session_manager import unlock_session


# =========================================================
# VAULTX THEME
# =========================================================

BG = "#0A0A1F"
CARD = "#16163A"
CYAN = "#22D3EE"
TEAL = "#7C3AED"
TEXT = "#F8FAFC"
MUTED = "#A5B4FC"
INPUT_BG = "#11112D"
BORDER = "#30305A"
SUCCESS = "#34D399"
WARNING = "#FBBF24"
DANGER = "#FB3B6B"


class AuthPage(ctk.CTkFrame):

    def __init__(self, parent, on_authenticated, vault_exists):

        super().__init__(
            parent,
            fg_color=BG,
            corner_radius=0,
        )

        self.on_authenticated = on_authenticated
        self.vault_exists = vault_exists

        self.password_visible = False
        self.is_submitting = False
        self.animation_job = None

        self.background_image = None
        self.background_label = None
        self.particles = []

        self._create_background()
        self._build_layout()
        self._create_animated_particles()

        self.after(100, self._animate_particles)

        self.bind("<Destroy>", self._on_destroy)

    # =====================================================
    # BACKGROUND
    # =====================================================

    def _create_background(self):

        width = max(self.winfo_screenwidth(), 800)
        height = max(self.winfo_screenheight(), 600)

        base = Image.new(
            "RGBA",
            (width, height),
            (8, 9, 20, 255),
        )

        glow = Image.new(
            "RGBA",
            (width, height),
            (0, 0, 0, 0),
        )

        draw = ImageDraw.Draw(glow)

        # Purple glow

        draw.ellipse(
            (
                int(width * 0.48),
                -int(height * 0.45),
                int(width * 1.20),
                int(height * 0.95),
            ),
            fill=(130, 20, 180, 175),
        )

        # Teal glow

        draw.ellipse(
            (
                -int(width * 0.35),
                int(height * 0.25),
                int(width * 0.55),
                int(height * 1.30),
            ),
            fill=(0, 160, 175, 165),
        )

        # Blue center glow

        draw.ellipse(
            (
                int(width * 0.20),
                int(height * 0.15),
                int(width * 0.80),
                int(height * 0.95),
            ),
            fill=(15, 65, 130, 90),
        )

        glow = glow.filter(
            ImageFilter.GaussianBlur(
                radius=int(min(width, height) * 0.12)
            )
        )

        base = Image.alpha_composite(base, glow)

        final_image = base.convert("RGB")

        self.background_image = ctk.CTkImage(
            light_image=final_image,
            dark_image=final_image,
            size=(width, height),
        )

        self.background_label = ctk.CTkLabel(
            self,
            text="",
            image=self.background_image,
        )

        self.background_label.place(
            x=0,
            y=0,
            relwidth=1,
            relheight=1,
        )

    # =====================================================
    # MAIN LAYOUT
    # =====================================================

    def _build_layout(self):

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.center = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )

        self.center.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.center.grid_rowconfigure(0, weight=1)
        self.center.grid_columnconfigure(0, weight=1)

        # Outer neon border

        self.glow_frame = ctk.CTkFrame(
            self.center,
            width=470,
            height=530,
            fg_color="#11112D",
            corner_radius=24,
            border_width=3,
            border_color="#30305A",
        )

        self.glow_frame.place(
            relx=0.5,
            rely=0.46,
            anchor="center",
        )

        self.glow_frame.pack_propagate(False)
        self.glow_frame.grid_propagate(False)

        # Inner card

        self.card = ctk.CTkFrame(
            self.glow_frame,
            fg_color=CARD,
            corner_radius=21,
            border_width=1,
            border_color="#30305A",
        )

        self.card.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5,
        )

        self._build_form()

        # Footer badge

        self.footer = ctk.CTkFrame(
            self.center,
            fg_color="#16163A",
            corner_radius=30,
            border_width=2,
            border_color="#30305A",
        )

        self.footer.place(
            relx=0.5,
            rely=0.89,
            anchor="center",
        )

        ctk.CTkLabel(
            self.footer,
            text="✦  VaultX  ·  OFFLINE  ·  PRIVATE  ·  SECURE",
            font=("Segoe UI", 12, "bold"),
            text_color=CYAN,
        ).pack(
            padx=25,
            pady=11,
        )

    # =====================================================
    # AUTHENTICATION FORM
    # =====================================================

    def _build_form(self):

        form = ctk.CTkFrame(
            self.card,
            fg_color="transparent",
        )

        form.pack(
            fill="both",
            expand=True,
            padx=42,
            pady=25,
        )

        # Logo

        ctk.CTkLabel(
            form,
            text="✦  VaultX",
            font=("Segoe UI", 34, "bold"),
            text_color=TEXT,
        ).pack(pady=(0, 3))

        ctk.CTkLabel(
            form,
            text="YOUR DIGITAL LIFE, SECURED.",
            font=("Segoe UI", 10, "bold"),
            text_color=CYAN,
        ).pack(pady=(0, 27))

        # Heading

        heading = (
            "Welcome Back"
            if self.vault_exists
            else "Create Your Vault"
        )

        subtitle = (
            "Your secure vault is waiting."
            if self.vault_exists
            else "Start protecting your digital life."
        )

        ctk.CTkLabel(
            form,
            text=heading,
            font=("Segoe UI", 23, "bold"),
            text_color=TEXT,
        ).pack(pady=(0, 7))

        ctk.CTkLabel(
            form,
            text=subtitle,
            font=("Segoe UI", 12),
            text_color=MUTED,
        ).pack(pady=(0, 25))

        # Password label

        ctk.CTkLabel(
            form,
            text="MASTER PASSWORD",
            font=("Segoe UI", 12, "bold"),
            text_color=TEXT,
        ).pack(anchor="w", pady=(0, 7))

        # Password entry

        self.password_entry = ctk.CTkEntry(
            form,
            height=45,
            fg_color=INPUT_BG,
            border_color="#30305A",
            border_width=1,
            corner_radius=8,
            text_color=TEXT,
            placeholder_text="Enter your master password",
            placeholder_text_color="#A5B4FC",
            show="•",
            font=("Segoe UI", 12),
        )

        self.password_entry.pack(fill="x")

        # Confirmation entry

        self.confirm_entry = None

        if not self.vault_exists:

            ctk.CTkLabel(
                form,
                text="CONFIRM MASTER PASSWORD",
                font=("Segoe UI", 12, "bold"),
                text_color=TEXT,
            ).pack(anchor="w", pady=(15, 7))

            self.confirm_entry = ctk.CTkEntry(
                form,
                height=45,
                fg_color=INPUT_BG,
                border_color="#30305A",
                border_width=1,
                corner_radius=8,
                text_color=TEXT,
                placeholder_text="Confirm your master password",
                placeholder_text_color="#A5B4FC",
                show="•",
                font=("Segoe UI", 12),
            )

            self.confirm_entry.pack(fill="x")

        # Visibility button

        self.visibility_button = ctk.CTkButton(
            form,
            text="◉  Show password",
            height=27,
            width=135,
            fg_color="transparent",
            hover_color="#252552",
            text_color=CYAN,
            font=("Segoe UI", 11),
            command=self.toggle_password_visibility,
        )

        self.visibility_button.pack(
            anchor="e",
            pady=(5, 5),
        )

        # Status label

        self.status_label = ctk.CTkLabel(
            form,
            text="",
            font=("Segoe UI", 11),
            text_color=DANGER,
            wraplength=350,
        )

        self.status_label.pack(pady=(0, 3))

        # Submit button

        button_text = (
            "UNLOCK VAULT"
            if self.vault_exists
            else "CREATE VAULT"
        )

        self.submit_button = ctk.CTkButton(
            form,
            text=button_text,
            height=48,
            corner_radius=9,
            fg_color=CARD,
            hover_color="#252552",
            border_width=2,
            border_color=CYAN,
            text_color=CYAN,
            font=("Segoe UI", 13, "bold"),
            command=self.authenticate,
        )

        self.submit_button.pack(
            fill="x",
            pady=(12, 13),
        )

        # Security information

        ctk.CTkLabel(
            form,
            text="🔒  Encrypted with AES-256-GCM",
            font=("Segoe UI", 10),
            text_color=MUTED,
        ).pack(pady=(2, 4))

        ctk.CTkLabel(
            form,
            text="Your master password cannot be reset.",
            font=("Segoe UI", 10),
            text_color="#87949D",
        ).pack(pady=(3, 0))

        # Keyboard support

        self.password_entry.bind(
            "<Return>",
            lambda event: self.authenticate(),
        )

        if self.confirm_entry:

            self.confirm_entry.bind(
                "<Return>",
                lambda event: self.authenticate(),
            )

        self.password_entry.focus_set()

    # =====================================================
    # ANIMATED PARTICLES
    # =====================================================

    def _create_animated_particles(self):

        # Keep particles around the outer edges so that
        # they do not cover the authentication card.

        positions = [
            (0.09, 0.14, 11),
            (0.18, 0.38, 8),
            (0.12, 0.76, 10),
            (0.23, 0.88, 9),
            (0.79, 0.17, 9),
            (0.89, 0.35, 14),
            (0.91, 0.72, 10),
            (0.78, 0.86, 8),
        ]

        for index, (x, y, size) in enumerate(positions):

            particle = ctk.CTkLabel(
                self,
                text="●",
                font=("Segoe UI", size),
                text_color=CYAN,
                fg_color="transparent",
            )

            particle.place(
                relx=x,
                rely=y,
                anchor="center",
            )

            self.particles.append({
                "widget": particle,
                "x": x,
                "y": y,
                "dx": 0.00010 if index % 2 == 0 else -0.00010,
                "dy": 0.00008 if index % 3 == 0 else -0.00008,
            })

    def _animate_particles(self):

        if not self.winfo_exists():
            return

        for particle in self.particles:

            particle["x"] += particle["dx"]
            particle["y"] += particle["dy"]

            if particle["x"] < 0.04 or particle["x"] > 0.96:
                particle["dx"] *= -1

            if particle["y"] < 0.05 or particle["y"] > 0.95:
                particle["dy"] *= -1

            particle["widget"].place(
                relx=particle["x"],
                rely=particle["y"],
                anchor="center",
            )

        self.animation_job = self.after(
            45,
            self._animate_particles,
        )

    def _on_destroy(self, event):

        if event.widget is not self:
            return

        if self.animation_job is not None:

            try:
                self.after_cancel(self.animation_job)
            except Exception:
                pass

            self.animation_job = None

    # =====================================================
    # PASSWORD VISIBILITY
    # =====================================================

    def toggle_password_visibility(self):

        self.password_visible = not self.password_visible

        character = "" if self.password_visible else "•"

        self.password_entry.configure(show=character)

        if self.confirm_entry:
            self.confirm_entry.configure(show=character)

        self.visibility_button.configure(
            text=(
                "◉  Hide password"
                if self.password_visible
                else "◉  Show password"
            )
        )

    # =====================================================
    # STATUS MESSAGE
    # =====================================================

    def show_status(self, message, color=DANGER):

        self.status_label.configure(
            text=message,
            text_color=color,
        )

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    def authenticate(self):

        if self.is_submitting:
            return

        password = self.password_entry.get()

        if not password:

            self.show_status(
                "Please enter your master password."
            )
            return

        if not self.vault_exists:

            confirmation = self.confirm_entry.get()

            if not confirmation:

                self.show_status(
                    "Please confirm your master password."
                )
                return

            if password != confirmation:

                self.show_status(
                    "The passwords do not match."
                )
                return

        self.is_submitting = True

        self.submit_button.configure(
            state="disabled",
            text="PLEASE WAIT...",
        )

        self.show_status(
            "Securing your vault...",
            CYAN,
        )

        self.update_idletasks()

        try:

            if self.vault_exists:

                unlock_session(password)

            else:

                create_vault(password)
                unlock_session(password)

            self.show_status(
                "Authentication successful!",
                SUCCESS,
            )

            self.after(
                300,
                self.on_authenticated,
            )

        except AuthenticationRateLimitedError as error:

            self.show_status(
                str(error),
                WARNING,
            )

        except VaultAlreadyExistsError:

            self.show_status(
                "A vault already exists. Restart VaultX."
            )

        except AuthenticationError:

            self.show_status(
                "Incorrect master password. Try again."
            )

        except (ValueError, TypeError) as error:

            self.show_status(str(error))

        except Exception:

            self.show_status(
                "Unable to authenticate. Please try again."
            )

        finally:

            self.is_submitting = False

            if self.winfo_exists():

                self.submit_button.configure(
                    state="normal",
                    text=(
                        "UNLOCK VAULT"
                        if self.vault_exists
                        else "CREATE VAULT"
                    ),
                )
