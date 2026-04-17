const form = document.getElementById("ipCalcForm");
const resultCard = document.getElementById("resultCard");
const resultGrid = document.getElementById("resultGrid");
const feedback = document.getElementById("feedback");
const resetBtn = document.getElementById("resetBtn");

function showFeedback(message, type = "error") {
    feedback.className = `feedback ${type}`;
    feedback.textContent = message;
}

function hideFeedback() {
    feedback.className = "feedback hidden";
    feedback.textContent = "";
}

function renderResult(data) {
    resultGrid.innerHTML = "";
    const entries = Object.entries(data);

    entries.forEach(([key, value]) => {
        const item = document.createElement("div");
        item.className = "result-item";

        const title = document.createElement("div");
        title.className = "key";
        title.textContent = key.replace(/_/g, " ");

        const content = document.createElement("div");
        content.className = "value";
        content.textContent = value === null ? "N/A" : String(value);

        item.appendChild(title);
        item.appendChild(content);
        resultGrid.appendChild(item);
    });

    resultCard.classList.remove("hidden");
}

function resolveErrorPayload(data, fallback) {
    if (!data) {
        return fallback;
    }

    if (typeof data === "string") {
        return data;
    }

    if (data.error) {
        return data.error;
    }

    const parts = [];
    Object.entries(data).forEach(([field, value]) => {
        if (Array.isArray(value)) {
            parts.push(`${field}: ${value.join(", ")}`);
        } else if (typeof value === "string") {
            parts.push(`${field}: ${value}`);
        }
    });

    return parts.length ? parts.join("\n") : fallback;
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    hideFeedback();
    resultCard.classList.add("hidden");

    const cidr = document.getElementById("cidr").value.trim();
    const ip = document.getElementById("ip").value.trim();
    const prefixRaw = document.getElementById("prefix").value.trim();
    const token = document.getElementById("token").value.trim();

    const payload = {};
    if (cidr) {
        payload.cidr = cidr;
    }
    if (ip) {
        payload.ip = ip;
    }
    if (prefixRaw) {
        payload.prefix = Number(prefixRaw);
    }

    const headers = {
        "Content-Type": "application/json",
    };
    if (token) {
        headers.Authorization = `Bearer ${token}`;
    }

    try {
        const response = await fetch("/api/ip-calculator", {
            method: "POST",
            headers,
            body: JSON.stringify(payload),
        });

        let data = null;
        try {
            data = await response.json();
        } catch (_error) {
            data = null;
        }

        if (!response.ok) {
            const errorText = resolveErrorPayload(data, "Request failed. Please check your input.");
            showFeedback(errorText, "error");
            return;
        }

        renderResult(data);
        showFeedback("Calculation completed successfully.", "success");
    } catch (_error) {
        showFeedback("Unable to reach backend API. Check server and CORS configuration.", "error");
    }
});

resetBtn.addEventListener("click", () => {
    hideFeedback();
    resultCard.classList.add("hidden");
    resultGrid.innerHTML = "";
});

