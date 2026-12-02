
import customtkinter as ctk
from deep_translator import MyMemoryTranslator
from langdetect import detect, LangDetectException
from PIL import Image
import threading
import os
import sys

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def resource_path(filename):
    base = getattr(
        sys, "_MEIPASS",
        os.path.dirname(os.path.abspath(__file__))
    )
    return os.path.join(base, filename)


LANGUAGES = {
    "Deutsch": "german",
    "Englisch": "english",
    "Französisch": "french",
    "Spanisch": "spanish",
    "Italienisch": "italian",
    "Niederländisch": "dutch",
    "Portugiesisch": "portuguese",
    "Polnisch": "polish",
    "Russisch": "russian",
    "Türkisch": "turkish",
    "Ukrainisch": "ukrainian",
    "Schwedisch": "swedish",
    "Dänisch": "danish",
    "Norwegisch": "norwegian bokmål",
    "Finnisch": "finnish",
    "Griechisch": "greek",
    "Tschechisch": "czech",
    "Ungarisch": "hungarian",
    "Rumänisch": "romanian",
    "Slowakisch": "slovak",
    "Slowenisch": "slovenian",
    "Kroatisch": "croatian",
    "Serbisch": "serbian",
    "Bulgarisch": "bulgarian",
    "Albanisch": "albanian",
    "Arabisch": "arabic",
    "Hebräisch": "hebrew",
    "Persisch": "persian",
    "Hindi": "hindi",
    "Bengalisch": "bengali",
    "Filipino": "filipino",
    "Japanisch": "japanese",
    "Chinesisch (vereinfacht)": "chinese simplified",
    "Chinesisch (traditionell)": "chinese traditional",
    "Koreanisch": "korean",
    "Thai": "thai",
    "Vietnamesisch": "vietnamese",
    "Indonesisch": "indonesian",
    "Malaiisch": "malay",
    "Laotisch": "lao",
    "Khmer": "khmer",
}

DETECT_MAP = {
    "de": "german",
    "en": "english",
    "fr": "french",
    "es": "spanish",
    "it": "italian",
    "nl": "dutch",
    "pt": "portuguese",
    "pl": "polish",
    "ru": "russian",
    "tr": "turkish",
    "uk": "ukrainian",
    "sv": "swedish",
    "da": "danish",
    "no": "norwegian bokmål",
    "fi": "finnish",
    "el": "greek",
    "cs": "czech",
    "hu": "hungarian",
    "ro": "romanian",
    "sk": "slovak",
    "sl": "slovenian",
    "hr": "croatian",
    "sr": "serbian",
    "bg": "bulgarian",
    "sq": "albanian",
    "ar": "arabic",
    "he": "hebrew",
    "fa": "persian",
    "hi": "hindi",
    "bn": "bengali",
    "tl": "filipino",
    "ja": "japanese",
    "zh-cn": "chinese simplified",
    "zh-tw": "chinese traditional",
    "zh": "chinese simplified",
    "ko": "korean",
    "th": "thai",
    "vi": "vietnamese",
    "id": "indonesian",
    "ms": "malay",
    "lo": "lao",
    "km": "khmer",
}


class AypecTranslator(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Aypec Translator PRO 3.3")
        self.geometry("1100x760")
        self.minsize(850, 650)
        self.configure(fg_color="#101323")

        self.live_job = None
        self.translation_running = False
        self.request_number = 0
        self.last_translated_text = ""

        self.create_interface()

    def create_interface(self):

        # Kopfbereich
        header = ctk.CTkFrame(
            self,
            fg_color="#191D35",
            corner_radius=18
        )
        header.pack(fill="x", padx=25, pady=(20, 15))

        # Logo
        try:
            logo_image = Image.open(
                resource_path("assets/logo.jpeg")
            )

            self.logo = ctk.CTkImage(
                light_image=logo_image,
                dark_image=logo_image,
                size=(75, 75)
            )

            ctk.CTkLabel(
                header,
                image=self.logo,
                text=""
            ).pack(side="left", padx=20, pady=15)

        except Exception:
            ctk.CTkLabel(
                header,
                text="A",
                font=("Arial", 42, "bold"),
                text_color="#9B7CFF"
            ).pack(side="left", padx=25)

        title_frame = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )
        title_frame.pack(side="left", pady=15)

        ctk.CTkLabel(
            title_frame,
            text="AYPEC TRANSLATOR",
            font=("Arial", 27, "bold"),
            text_color="white"
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame,
            text="PRO 3.3  •  Live Translator",
            font=("Arial", 13),
            text_color="#A8A9C5"
        ).pack(anchor="w")

        self.mode_button = ctk.CTkButton(
            header,
            text="☀ Hellmodus",
            width=120,
            fg_color="#7555D9",
            hover_color="#6242C5",
            command=self.toggle_mode
        )
        self.mode_button.pack(side="right", padx=20)

        # Sprachauswahl
        language_frame = ctk.CTkFrame(
            self,
            fg_color="#191D35",
            corner_radius=15
        )
        language_frame.pack(fill="x", padx=25, pady=10)

        language_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            language_frame,
            text="VON",
            font=("Arial", 12, "bold"),
            text_color="#A8A9C5"
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        ctk.CTkLabel(
            language_frame,
            text="NACH",
            font=("Arial", 12, "bold"),
            text_color="#A8A9C5"
        ).grid(row=0, column=1, padx=15, pady=(15, 5), sticky="w")

        self.source = ctk.CTkComboBox(
            language_frame,
            values=["Automatisch erkennen"] + list(LANGUAGES.keys()),
            height=42,
            font=("Arial", 14),
            corner_radius=10,
            border_color="#7555D9",
            button_color="#7555D9"
        )
        self.source.grid(
            row=1, column=0, padx=15, pady=(0, 15), sticky="ew"
        )
        self.source.set("Automatisch erkennen")

        self.target = ctk.CTkComboBox(
            language_frame,
            values=list(LANGUAGES.keys()),
            height=42,
            font=("Arial", 14),
            corner_radius=10,
            border_color="#7555D9",
            button_color="#7555D9"
        )
        self.target.grid(
            row=1, column=1, padx=15, pady=(0, 15), sticky="ew"
        )
        self.target.set("Deutsch")

        # Textfelder
        text_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        text_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        text_frame.grid_columnconfigure((0, 1), weight=1)
        text_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            text_frame,
            text="DEIN TEXT",
            font=("Arial", 14, "bold"),
            text_color="white"
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        # Überschrift mit Kopieren-Button
        output_header = ctk.CTkFrame(
            text_frame,
            fg_color="transparent"
        )
        output_header.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=5,
            pady=5
        )

        output_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            output_header,
            text="ÜBERSETZUNG",
            font=("Arial", 14, "bold"),
            text_color="white"
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            output_header,
            text="📋 Kopieren",
            width=110,
            height=30,
            fg_color="#7555D9",
            hover_color="#6242C5",
            command=self.copy_text
        ).grid(row=0, column=1, sticky="e")

        self.input_box = ctk.CTkTextbox(
            text_frame,
            corner_radius=14,
            fg_color="#191D35",
            text_color="white",
            border_color="#35395C",
            border_width=1,
            font=("Arial", 16),
            wrap="word"
        )
        self.input_box.grid(
            row=1, column=0, sticky="nsew", padx=(0, 8), pady=5
        )

        self.output_box = ctk.CTkTextbox(
            text_frame,
            corner_radius=14,
            fg_color="#191D35",
            text_color="#D7CCFF",
            border_color="#7555D9",
            border_width=1,
            font=("Arial", 16),
            wrap="word"
        )
        self.output_box.grid(
            row=1, column=1, sticky="nsew", padx=(8, 0), pady=5
        )

        # Enter = Übersetzen
        self.input_box.bind(
            "<Return>",
            self.enter_translate
        )

        # Shift + Enter = Zeilenumbruch
        self.input_box.bind(
            "<Shift-Return>",
            self.shift_enter
        )

        # Live-Übersetzung
        self.input_box.bind(
            "<KeyRelease>",
            self.on_text_change
        )

        # Buttons
        button_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        button_frame.pack(
            fill="x",
            padx=25,
            pady=15
        )

        self.translate_button = ctk.CTkButton(
            button_frame,
            text="✦  JETZT ÜBERSETZEN",
            height=52,
            font=("Arial", 16, "bold"),
            fg_color="#7555D9",
            hover_color="#6242C5",
            corner_radius=12,
            command=self.start_translation
        )
        self.translate_button.pack(fill="x", pady=(0, 10))

        ctk.CTkButton(
            button_frame,
            text="Eingabe löschen",
            height=40,
            fg_color="#292D49",
            hover_color="#3A3E60",
            command=self.clear_text
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(0, 5)
        )

        ctk.CTkButton(
            button_frame,
            text="Ausgabe löschen",
            height=40,
            fg_color="#292D49",
            hover_color="#3A3E60",
            command=self.clear_output
        ).pack(
            side="left",
            expand=True,
            fill="x",
            padx=(5, 0)
        )

        self.status = ctk.CTkLabel(
            self,
            text="Bereit • Aypec Translator PRO 3.3",
            font=("Arial", 12),
            text_color="#A8A9C5"
        )
        self.status.pack(pady=(0, 12))

    # Enter übersetzt sofort
    def enter_translate(self, event):
        self.start_translation()
        return "break"

    # Shift + Enter fügt neue Zeile ein
    def shift_enter(self, event):
        self.input_box.insert("insert", "\n")
        return "break"

    # Automatische Live-Übersetzung
    def on_text_change(self, event=None):

        if event and event.keysym in (
            "Return", "Shift_L", "Shift_R"
        ):
            return

        if self.live_job:
            self.after_cancel(self.live_job)
            self.live_job = None

        current_text = self.input_box.get(
            "1.0", "end"
        ).strip()

        if not current_text:
            return

        if current_text == self.last_translated_text:
            return

        self.live_job = self.after(
            1200,
            self.start_translation
        )

    def start_translation(self):

        if self.live_job:
            self.after_cancel(self.live_job)
            self.live_job = None

        text = self.input_box.get(
            "1.0", "end"
        ).strip()

        if not text:
            self.status.configure(
                text="Bitte zuerst einen Text eingeben."
            )
            return

        if len(text) > 5000:
            self.status.configure(
                text="Der Text ist zu lang. Maximal 5000 Zeichen."
            )
            return

        # Bei laufender Anfrage wird die neue Übersetzung vorgemerkt
        if self.translation_running:
            self.pending_translation = True
            return

        source_label = self.source.get()
        target_label = self.target.get()

        if target_label not in LANGUAGES:
            self.status.configure(
                text="Bitte eine gültige Zielsprache wählen."
            )
            return

        target_language = LANGUAGES[target_label]

        if source_label == "Automatisch erkennen":
            try:
                detected_code = detect(text)
                source_language = DETECT_MAP.get(
                    detected_code
                )

                if not source_language:
                    self.status.configure(
                        text=f"Sprache ({detected_code}) wird nicht unterstützt."
                    )
                    return

            except LangDetectException:
                self.status.configure(
                    text="Sprache konnte nicht erkannt werden."
                )
                return

        else:
            source_language = LANGUAGES.get(source_label)

        if source_language == target_language:
            self.status.configure(
                text="Quell- und Zielsprache sind identisch."
            )
            return

        self.translation_running = True
        self.pending_translation = False
        self.request_number += 1

        request_number = self.request_number
        self.active_text = text

        self.translate_button.configure(
            state="disabled",
            text="ÜBERSETZE ..."
        )

        self.status.configure(
            text="Übersetzung läuft ..."
        )

        threading.Thread(
            target=self.translate_worker,
            args=(
                text,
                source_language,
                target_language,
                request_number
            ),
            daemon=True
        ).start()

    def translate_worker(
        self,
        text,
        source,
        target,
        request_number
    ):

        try:
            result = MyMemoryTranslator(
                source=source,
                target=target
            ).translate(text)

            self.after(
                0,
                self.show_result,
                result,
                request_number
            )

        except Exception as error:
            self.after(
                0,
                self.show_error,
                str(error),
                request_number
            )

    def show_result(self, result, request_number):

        if request_number != self.request_number:
            return

        self.translation_running = False
        self.last_translated_text = self.active_text

        self.output_box.delete("1.0", "end")
        self.output_box.insert(
            "1.0",
            result or "Keine Übersetzung erhalten."
        )

        self.translate_button.configure(
            state="normal",
            text="✦  JETZT ÜBERSETZEN"
        )

        self.status.configure(
            text="Übersetzung erfolgreich abgeschlossen."
        )

        current_text = self.input_box.get(
            "1.0", "end"
        ).strip()

        if current_text != self.last_translated_text:
            self.on_text_change()

    def show_error(self, error, request_number):

        if request_number != self.request_number:
            return

        self.translation_running = False

        self.translate_button.configure(
            state="normal",
            text="✦  JETZT ÜBERSETZEN"
        )

        self.status.configure(
            text="Fehler: " + error[:150]
        )

        current_text = self.input_box.get(
            "1.0", "end"
        ).strip()

        if current_text != self.active_text:
            self.on_text_change()

    # Übersetzung kopieren
    def copy_text(self):

        result = self.output_box.get(
            "1.0", "end"
        ).strip()

        if result:
            self.clipboard_clear()
            self.clipboard_append(result)
            self.status.configure(
                text="Übersetzung wurde kopiert."
            )
        else:
            self.status.configure(
                text="Es gibt noch nichts zu kopieren."
            )

    # Eingabe löschen
    def clear_text(self):

        if self.live_job:
            self.after_cancel(self.live_job)
            self.live_job = None

        self.input_box.delete("1.0", "end")
        self.last_translated_text = ""

        self.status.configure(
            text="Eingabefeld geleert."
        )

    # Ausgabe löschen
    def clear_output(self):

        self.output_box.delete("1.0", "end")

        self.status.configure(
            text="Ausgabefeld geleert."
        )

    # Hell- und Dunkelmodus
    def toggle_mode(self):

        if ctk.get_appearance_mode() == "Dark":

            ctk.set_appearance_mode("light")
            self.configure(fg_color="#E9EAF3")
            self.mode_button.configure(
                text="🌙 Dunkelmodus"
            )

        else:

            ctk.set_appearance_mode("dark")
            self.configure(fg_color="#101323")
            self.mode_button.configure(
                text="☀ Hellmodus"
            )


if __name__ == "__main__":
    app = AypecTranslator()
    app.pending_translation = False
    app.active_text = ""
    app.mainloop()
