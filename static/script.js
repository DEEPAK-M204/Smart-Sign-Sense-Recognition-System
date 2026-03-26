document.addEventListener("DOMContentLoaded", () => {

  const statusEl       = document.getElementById("status");
  const predictionEl   = document.getElementById("prediction");
  const languageSelect = document.getElementById("language");

  // Sentence output element
  const sentenceEl     = document.getElementById("sentence-output");

  // Track the last predicted sign so feedback form can pre-fill it
  let lastPredictedSign = "Unknown";

  // ── Tab switching ──
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      document.querySelectorAll(".tab-content").forEach(t => t.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    });
  });

  // ── Language buttons ──
  document.querySelectorAll(".lang-btn").forEach(btn => {
    btn.addEventListener("click", async () => {
      document.querySelectorAll(".lang-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      languageSelect.value = btn.dataset.lang;
      lastSpokenTs = null;
      await fetch("/set_language", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lang: btn.dataset.lang }),
      });
    });
  });

  // Also handle the <select> dropdown change
  if (languageSelect) {
    languageSelect.addEventListener("change", async () => {
      const lang = languageSelect.value;
      // Sync button highlight
      document.querySelectorAll(".lang-btn").forEach(b => {
        b.classList.toggle("active", b.dataset.lang === lang);
      });
      lastSpokenTs = null;
      await fetch("/set_language", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lang }),
      });
    });
  }

  // ── Polling for single-sign prediction ──
  let lastSpokenTs = null;

  async function getPrediction() {
    try {
      const res = await fetch("/infer");
      if (!res.ok) throw new Error("No response");
      // Read as text first, then parse — preserves UTF-8 characters
      const rawText = await res.text();
      const data = JSON.parse(rawText);
      const sign = data.sign || "Stopped";
      const ts   = data.ts   || null;

      if (sign === "Stopped") {
        statusEl.textContent = "✋ Detection stopped";
      } else if (
        sign === "No hand detected" ||
        sign === "Unsure" ||
        sign.startsWith("Unsure")
      ) {
        statusEl.textContent = "🟠 Waiting for hand...";
      } else {
        statusEl.textContent = "🟢 Detecting...";
        if (ts !== lastSpokenTs) {
          lastSpokenTs = ts;
          lastPredictedSign = sign;
          // Display the already-translated sign from backend
          predictionEl.innerHTML = `🖐 <strong>${sign}</strong>`;
        }
      }
    } catch (err) {
      statusEl.textContent = "⚠️ Connection lost.";
    }
    setTimeout(getPrediction, 1500);
  }

  // ── Polling for sentence output ──
  async function getSentence() {
    try {
      const res = await fetch("/sentence");
      if (!res.ok) throw new Error("No response");
      const rawText = await res.text();
      const data = JSON.parse(rawText);

      if (sentenceEl) {
        if (data.text && data.text.trim()) {
          sentenceEl.innerHTML = `<strong>${data.text}</strong>`;
          // Show original English below if not English
          if (data.lang !== "en" && data.words && data.words.length > 0) {
            sentenceEl.innerHTML += `<br><span style="font-size:0.65em;color:#64748b;font-family:'Rajdhani',sans-serif;">(${data.words.join(" ")})</span>`;
          }
        } else {
          sentenceEl.innerHTML = `<span style="color:#64748b;">Waiting for sentence...</span>`;
        }
      }
    } catch (err) {
      // silent
    }
    setTimeout(getSentence, 2000);
  }

  // ── Clear sentence ──
  const clearBtn = document.getElementById("clear-sentence");
  if (clearBtn) {
    clearBtn.addEventListener("click", async () => {
      await fetch("/clear_sentence", { method: "POST" });
      if (sentenceEl) {
        sentenceEl.innerHTML = `<span style="color:#64748b;">Sentence cleared</span>`;
      }
    });
  }

  // ── Feedback ──
  document.getElementById("feedback-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const correct = document.getElementById("correct-word").value.trim();
    const res = await fetch("/feedback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        predicted_label: lastPredictedSign,
        correct_label:   correct,
        notes: ""
      }),
    });
    const rawText = await res.text();
    const result = JSON.parse(rawText);
    document.getElementById("feedback-msg").textContent = result.message;
    document.getElementById("correct-word").value = "";
    setTimeout(() => document.getElementById("feedback-msg").textContent = "", 3000);
  });

  getPrediction();
  getSentence();
});
