const speechLocales = { de: "de-DE", en: "en-US", pt: "pt-PT", no: "nb-NO", tl: "fil-PH" };
const speechErrors = {
  "not-allowed": "Mikrofon oder Spracherkennung wurde blockiert. Prüfe die Berechtigungen für diese Website und deinen Browser.",
  "service-not-allowed": "Die Spracherkennung ist hier gesperrt. Öffne die HTTPS-Adresse direkt in Safari oder Chrome.",
  "audio-capture": "Der Browser konnte kein Mikrofon öffnen. Prüfe die Geräte- und Websiteberechtigungen.",
  "no-speech": "Keine Sprache erkannt. Tippe erneut und sprich, sobald „Ich höre zu“ erscheint.",
  network: "Der Sprachdienst ist nicht erreichbar. Prüfe die Internetverbindung oder verwende die Eingabe per Tastatur.",
  "language-not-supported": "Der Sprachdienst unterstützt diese Sprache nicht. Du kannst den Text eingeben."
};
let activeRecognition;
let conversationBusy = false;

function recognizeSpeech(language, feedback, button) {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (activeRecognition) {
    if (activeRecognition.button === button) activeRecognition.recognition.stop();
    else feedback.textContent = "Eine Aufnahme läuft bereits.";
    return Promise.resolve("");
  }
  if (!window.isSecureContext || !Recognition) {
    feedback.textContent = "Spracherkennung ist hier nicht verfügbar. Öffne die HTTPS-Adresse direkt in Safari oder Chrome oder verwende das Mikrofon deiner Tastatur.";
    return Promise.resolve("");
  }

  return new Promise(resolve => {
    const recognition = new Recognition();
    const label = button.textContent;
    let transcript = "";
    let finished = false;
    let timeout;
    function finish(message) {
      if (finished) return;
      finished = true;
      clearTimeout(timeout);
      activeRecognition = undefined;
      button.textContent = label;
      if (message) feedback.textContent = message;
      resolve(transcript);
    }
    activeRecognition = { recognition, button };
    recognition.lang = speechLocales[language] || language;
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.onstart = () => {
      button.textContent = "Aufnahme beenden";
      feedback.textContent = "Ich höre zu … (" + langName(language) + ")";
    };
    recognition.onresult = event => {
      transcript = event.results[event.resultIndex][0].transcript.trim();
    };
    recognition.onerror = event => finish(speechErrors[event.error] || "Spracherkennung beendet. Bitte versuche es erneut oder tippe den Text.");
    recognition.onend = () => finish(transcript ? "" : speechErrors["no-speech"]);
    feedback.textContent = "Mikrofon wird geöffnet …";
    if ("speechSynthesis" in window) speechSynthesis.cancel();
    try {
      recognition.start();
      timeout = setTimeout(() => {
        recognition.abort();
        finish("Die Aufnahme wurde beendet. Bitte versuche es erneut.");
      }, 30000);
    } catch {
      finish("Das Mikrofon konnte nicht gestartet werden. Prüfe die Berechtigungen und versuche es erneut.");
    }
  });
}

function initialSpeechLanguage() {
  const browserLanguage = (navigator.language || "de").split("-")[0];
  return Object.values(languages).includes(browserLanguage) ? browserLanguage : "de";
}

async function startDictation() {
  const language = source.value === "auto" ? initialSpeechLanguage() : source.value;
  const transcript = await recognizeSpeech(language, status, $("dictationButton"));
  if (!transcript) return;
  input.value = transcript;
  scheduleTranslation();
}

async function conversationSpeak(side, typed = false) {
  const feedback = $("conversationStatus");
  const isSource = side === "source";
  const spoken = $("conversationText");
  const button = $(isSource ? "conversationSource" : "conversationTarget");
  if (activeRecognition && !typed) {
    await recognizeSpeech("", feedback, button);
    return;
  }
  if (conversationBusy) return;

  const left = source.value;
  const right = target.value;
  if (left === "auto") {
    feedback.textContent = "Wähle oben eine Ausgangssprache für das Gespräch. So kennt das Mikrofon beide Sprachen.";
    source.focus();
    return;
  }
  if (left === right) {
    feedback.textContent = "Wähle oben zwei verschiedene Sprachen.";
    return;
  }
  const from = isSource ? left : right;
  const to = isSource ? right : left;

  conversationBusy = true;
  try {
    const text = typed ? spoken.value.trim() : await recognizeSpeech(from, feedback, button);
    if (!text) {
      if (typed) feedback.textContent = "Gib einen Gesprächsbeitrag ein.";
      return;
    }
    spoken.value = text;
    feedback.textContent = "Übersetze …";
    const translated = await requestTranslation(text, from, to);
    const result = $("conversationResult");
    result.classList.remove("hidden");
    result.textContent = (isSource ? "Du" : "Andere Person") + " · " + langName(from) + "\n" + text
      + "\n\nÜbersetzung · " + langName(to) + "\n" + translated;
    recordTranslation(text, translated, from, to);
    feedback.textContent = "Gespräch übersetzt ✓";
    speak(translated, to, feedback);
  } catch (error) {
    feedback.textContent = "Übersetzung fehlgeschlagen: " + error.message;
  } finally {
    conversationBusy = false;
  }
}

const cameraPreview = $("cameraPreview");
const ocrStatus = $("ocrStatus");
let cameraGeneration = 0;
let imageGeneration = 0;
let cameraStream;
let ocrWorker;
let tesseractScript;
const ocrLanguages = {
  de:"deu", en:"eng", fr:"fra", es:"spa", it:"ita", nl:"nld", pt:"por", pl:"pol",
  ru:"rus", tr:"tur", uk:"ukr", sv:"swe", da:"dan", no:"nor", fi:"fin", el:"ell",
  cs:"ces", hu:"hun", ro:"ron", sk:"slk", sl:"slv", hr:"hrv", sr:"srp", bg:"bul",
  sq:"sqi", ar:"ara", he:"heb", fa:"fas", hi:"hin", bn:"ben", tl:"tgl", ja:"jpn",
  "zh-CN":"chi_sim", "zh-TW":"chi_tra", ko:"kor", th:"tha", vi:"vie", id:"ind",
  ms:"msa", lo:"lao", km:"khm"
};

function stopCamera() {
  cameraGeneration++;
  cameraStream?.getTracks().forEach(track => track.stop());
  cameraStream = undefined;
  cameraPreview.srcObject = null;
  cameraPreview.classList.add("hidden");
  $("captureImage").classList.add("hidden");
  $("openCamera").disabled = false;
}

async function startCamera() {
  if (!navigator.mediaDevices?.getUserMedia) {
    ocrStatus.textContent = "Die Live-Kamera benötigt eine direkte HTTPS-Verbindung. Du kannst hier ein Foto auswählen.";
    return;
  }
  stopCamera();
  const generation = cameraGeneration;
  $("openCamera").disabled = true;
  ocrStatus.textContent = "Warte auf Kamerazugriff …";
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: false, video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 } }
    });
    if (generation !== cameraGeneration) {
      stream.getTracks().forEach(track => track.stop());
      return;
    }
    cameraStream = stream;
    cameraPreview.srcObject = stream;
    cameraPreview.classList.remove("hidden");
    await cameraPreview.play();
    if (generation !== cameraGeneration) return;
    $("captureImage").classList.remove("hidden");
    ocrStatus.textContent = "Richte die Kamera auf den Text und nimm ein Bild auf.";
  } catch (error) {
    if (generation !== cameraGeneration) return;
    stopCamera();
    ocrStatus.textContent = error.name === "NotAllowedError"
      ? "Kamerazugriff blockiert. Erlaube ihn in den Website-Einstellungen oder wähle ein Foto aus."
      : "Kamera nicht verfügbar. Wähle ein Foto aus.";
  }
}

function captureImage() {
  if (!cameraPreview.videoWidth) return;
  const canvas = document.createElement("canvas");
  const scale = Math.min(1, 2000 / Math.max(cameraPreview.videoWidth, cameraPreview.videoHeight));
  canvas.width = Math.round(cameraPreview.videoWidth * scale);
  canvas.height = Math.round(cameraPreview.videoHeight * scale);
  canvas.getContext("2d").drawImage(cameraPreview, 0, 0, canvas.width, canvas.height);
  readImageText(canvas);
}

function readUploadedImage() {
  const photo = $("cameraFile").files[0];
  if (!photo) {
    ocrStatus.textContent = "Wähle zuerst ein Foto aus.";
    return;
  }
  readImageText(photo);
}

function loadTesseract() {
  if (!tesseractScript) {
    tesseractScript = new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js";
      script.onload = () => resolve(window.Tesseract);
      script.onerror = () => {
        tesseractScript = undefined;
        script.remove();
        reject(new Error("Texterkennung konnte nicht geladen werden. Prüfe die Internetverbindung."));
      };
      document.head.append(script);
    });
  }
  return tesseractScript;
}

function cancelOcr() {
  imageGeneration++;
  if (ocrWorker) {
    const cancel = ocrWorker;
    ocrWorker = undefined;
    cancel();
  }
  $("readPhoto").disabled = false;
  ocrStatus.textContent = "";
}

async function readImageText(image) {
  stopCamera();
  cancelOcr();
  const generation = imageGeneration;
  const language = ocrLanguages[source.value] || "deu+eng";
  $("readPhoto").disabled = true;
  ocrStatus.textContent = "Texterkennung wird geladen …";
  let worker;
  let timeout;
  try {
    timeout = setTimeout(() => {
      if (generation !== imageGeneration) return;
      cancelOcr();
      ocrStatus.textContent = "Die Texterkennung hat zu lange gedauert. Prüfe deine Verbindung und versuche es erneut.";
    }, 90000);
    const engine = await loadTesseract();
    if (generation !== imageGeneration) return;
    worker = await engine.createWorker(language, 1, {
      workerPath: "https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/worker.min.js",
      corePath: "https://cdn.jsdelivr.net/npm/tesseract.js-core@5.1.1",
      errorHandler: console.error,
      logger: update => {
        if (generation === imageGeneration && update.status === "recognizing text") {
          ocrStatus.textContent = "Texterkennung: " + Math.round(update.progress * 100) + " %";
        }
      }
    });
    if (generation !== imageGeneration) return;
    const canceled = new Promise(resolve => {
      ocrWorker = resolve;
    });
    const result = await Promise.race([worker.recognize(image), canceled]);
    if (generation !== imageGeneration) return;
    const text = result.data.text.trim();
    if (!text) throw new Error("Kein Text erkannt. Versuche ein schärferes Foto mit mehr Licht.");
    input.value = text;
    closeModal("cameraModal");
    await translateText();
  } catch (error) {
    if (generation === imageGeneration) ocrStatus.textContent = "Foto konnte nicht gelesen werden: " + error.message;
  } finally {
    clearTimeout(timeout);
    if (worker) await worker.terminate().catch(() => {});
    if (generation === imageGeneration) {
      ocrWorker = undefined;
      $("readPhoto").disabled = false;
    }
  }
}

window.addEventListener("pagehide", () => {
  stopCamera();
  cancelOcr();
  activeRecognition?.recognition.abort();
});
