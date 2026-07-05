// Scaleon AI Proposal Generator — front-end interactions
// Handles: view switching, ambient particles, cursor spotlight,
// letter-split brand animation, magnetic/ripple button, progress
// ring + percentage during loading, confetti burst on success,
// and the form submission itself.

const formView = document.getElementById("formView");
const loadingView = document.getElementById("loadingView");
const resultView = document.getElementById("resultView");
const form = document.getElementById("proposalForm");
const formError = document.getElementById("formError");
const loadingStatus = document.getElementById("loadingStatus");
const loadingPercent = document.getElementById("loadingPercent");
const progressRing = document.getElementById("progressRing");
const downloadBtn = document.getElementById("downloadBtn");
const proposalPreview = document.getElementById("proposalPreview");
const newProposalBtn = document.getElementById("newProposalBtn");
const listenBtn = document.getElementById("listenBtn");
const listenLabel = document.getElementById("listenLabel");
const generateBtn = document.querySelector(".btn-generate");
const brandPanel = document.getElementById("brandPanel");
const spotlight = document.getElementById("spotlight");
const particleField = document.getElementById("particleField");
const brandWord = document.getElementById("brandWord");
const confettiBurst = document.getElementById("confettiBurst");

const STATUS_MESSAGES = [
  "Reading the brief…",
  "Understanding the client's needs…",
  "Drafting the approach…",
  "Pricing the scope of work…",
  "Polishing the final draft…",
];

let statusInterval = null;
let percentInterval = null;

function showView(view) {
  [formView, loadingView, resultView].forEach((v) => v.classList.remove("is-active"));
  view.classList.add("is-active");
}

// ---------------------------------------------------------------
// Ambient floating particles in the brand panel
// ---------------------------------------------------------------
function spawnParticles(count = 18) {
  for (let i = 0; i < count; i++) {
    const p = document.createElement("div");
    p.className = "particle";
    const size = 2 + Math.random() * 4;
    p.style.width = size + "px";
    p.style.height = size + "px";
    p.style.left = Math.random() * 100 + "%";
    p.style.bottom = "-20px";
    p.style.animationDuration = 8 + Math.random() * 10 + "s";
    p.style.animationDelay = Math.random() * 12 + "s";
    particleField.appendChild(p);
  }
}
spawnParticles();

// ---------------------------------------------------------------
// Cursor spotlight follows mouse within the brand panel
// ---------------------------------------------------------------
brandPanel.addEventListener("mousemove", (e) => {
  const rect = brandPanel.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 100;
  const y = ((e.clientY - rect.top) / rect.height) * 100;
  spotlight.style.setProperty("--x", x + "%");
  spotlight.style.setProperty("--y", y + "%");
});

// ---------------------------------------------------------------
// Split "Scaleon" into individual letters so each animates in
// with its own stagger delay
// ---------------------------------------------------------------
(function splitBrandWord() {
  const word = brandWord.textContent;
  brandWord.textContent = "";
  [...word].forEach((ch, i) => {
    const span = document.createElement("span");
    span.className = "letter";
    span.textContent = ch;
    span.style.animationDelay = 0.35 + i * 0.06 + "s";
    brandWord.appendChild(span);
  });
})();

// ---------------------------------------------------------------
// Magnetic hover + ripple-on-click for the generate button
// ---------------------------------------------------------------
generateBtn.addEventListener("mousemove", (e) => {
  const rect = generateBtn.getBoundingClientRect();
  const x = e.clientX - rect.left - rect.width / 2;
  const y = e.clientY - rect.top - rect.height / 2;
  generateBtn.style.transform = `translate(${x * 0.06}px, ${y * 0.35}px) translateY(-2px)`;
});
generateBtn.addEventListener("mouseleave", () => {
  generateBtn.style.transform = "";
});
generateBtn.addEventListener("click", (e) => {
  const rect = generateBtn.getBoundingClientRect();
  const ripple = document.createElement("span");
  ripple.className = "ripple";
  const size = Math.max(rect.width, rect.height);
  ripple.style.width = ripple.style.height = size + "px";
  ripple.style.left = e.clientX - rect.left - size / 2 + "px";
  ripple.style.top = e.clientY - rect.top - size / 2 + "px";
  generateBtn.appendChild(ripple);
  setTimeout(() => ripple.remove(), 650);
});

// ---------------------------------------------------------------
// Loading status messages + fake-but-reassuring progress percentage
// ---------------------------------------------------------------
function startStatusCycle() {
  let i = 0;
  loadingStatus.textContent = STATUS_MESSAGES[0];
  statusInterval = setInterval(() => {
    i = (i + 1) % STATUS_MESSAGES.length;
    loadingStatus.style.opacity = 0;
    loadingStatus.style.transform = "translateY(4px)";
    setTimeout(() => {
      loadingStatus.textContent = STATUS_MESSAGES[i];
      loadingStatus.style.opacity = 1;
      loadingStatus.style.transform = "translateY(0)";
    }, 200);
  }, 1800);
}

function startPercentCycle() {
  const circumference = 540; // matches stroke-dasharray in CSS
  let percent = 0;
  progressRing.style.strokeDashoffset = circumference;
  loadingPercent.textContent = "0%";

  percentInterval = setInterval(() => {
    // Creeps up but slows down near the end, capping at 95% until
    // the real response arrives - never lies about being "done"
    // before it actually is.
    const remaining = 95 - percent;
    percent += Math.max(0.4, remaining * 0.06);
    if (percent > 95) percent = 95;
    loadingPercent.textContent = Math.round(percent) + "%";
    progressRing.style.strokeDashoffset = circumference - (percent / 100) * circumference;
  }, 120);
}

function finishPercentCycle() {
  clearInterval(percentInterval);
  const circumference = 540;
  loadingPercent.textContent = "100%";
  progressRing.style.strokeDashoffset = 0;
}

function stopStatusCycle() {
  if (statusInterval) clearInterval(statusInterval);
  if (percentInterval) clearInterval(percentInterval);
}

// ---------------------------------------------------------------
// Confetti burst - small gold pieces flying outward from the badge
// ---------------------------------------------------------------
function fireConfetti() {
  confettiBurst.innerHTML = "";
  const pieceCount = 24;
  for (let i = 0; i < pieceCount; i++) {
    const piece = document.createElement("div");
    piece.className = "confetti-piece";
    const angle = (Math.PI * 2 * i) / pieceCount + Math.random() * 0.3;
    const distance = 40 + Math.random() * 50;
    const tx = Math.cos(angle) * distance;
    const ty = Math.sin(angle) * distance;
    const rot = Math.random() * 360;
    piece.style.setProperty("--tx", tx + "px");
    piece.style.setProperty("--ty", ty + "px");
    piece.style.setProperty("--rot", rot + "deg");
    piece.style.background = Math.random() > 0.5 ? "#e8c766" : "#c9a227";
    piece.style.animationDelay = Math.random() * 0.1 + "s";
    confettiBurst.appendChild(piece);
  }
  setTimeout(() => { confettiBurst.innerHTML = ""; }, 1200);
}

// ---------------------------------------------------------------
// Form submission
// ---------------------------------------------------------------
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  formError.hidden = true;

  const formData = new FormData(form);

  showView(loadingView);
  startStatusCycle();
  startPercentCycle();

  try {
    const response = await fetch("/generate", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok || !data.success) {
      throw new Error(data.error || "Something went wrong. Please try again.");
    }

    finishPercentCycle();
    stopStatusCycle();

    proposalPreview.textContent = data.proposal_text;
    downloadBtn.href = "/download/" + data.pdf_filename;

    showView(resultView);
    fireConfetti();
  } catch (err) {
    stopStatusCycle();
    showView(formView);
    formError.textContent = err.message || "Something went wrong. Please try again.";
    formError.hidden = false;
  }
});

newProposalBtn.addEventListener("click", () => {
  window.speechSynthesis.cancel();
  listenBtn.classList.remove("is-speaking");
  listenLabel.textContent = "Listen to proposal";
  form.reset();
  showView(formView);
});

// ---------------------------------------------------------------
// "Listen to proposal" - reads the generated text aloud using the
// browser's built-in text-to-speech (Web Speech API). No extra
// API or cost involved - it runs entirely on the user's device.
// ---------------------------------------------------------------
if ("speechSynthesis" in window) {
  listenBtn.addEventListener("click", () => {
    const synth = window.speechSynthesis;

    if (synth.speaking) {
      synth.cancel();
      listenBtn.classList.remove("is-speaking");
      listenLabel.textContent = "Listen to proposal";
      return;
    }

    const utterance = new SpeechSynthesisUtterance(proposalPreview.textContent);
    utterance.rate = 1;
    utterance.pitch = 1;

    utterance.onstart = () => {
      listenBtn.classList.add("is-speaking");
      listenLabel.textContent = "Stop listening";
    };
    utterance.onend = () => {
      listenBtn.classList.remove("is-speaking");
      listenLabel.textContent = "Listen to proposal";
    };
    utterance.onerror = () => {
      listenBtn.classList.remove("is-speaking");
      listenLabel.textContent = "Listen to proposal";
    };

    synth.speak(utterance);
  });
} else {
  listenBtn.hidden = true;
}
