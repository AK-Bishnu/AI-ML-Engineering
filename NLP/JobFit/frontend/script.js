
const API_BASE = "/api";

const $ = (id) => document.getElementById(id);

function showMessage(id, message, type = "") {
    const element = $(id);
    element.textContent = message;
    element.className = `message ${type}`;
}

async function apiRequest(url, options = {}) {
    const response = await fetch(`${API_BASE}${url}`, {
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        },
        ...options
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || data.message || `Request failed (${response.status})`);
    }

    return data;
}

// ------------------------------
// Candidate Profile
// ------------------------------

// The salary inputs were removed from the UI. The backend schema still
// accepts these fields, so any values already saved are kept and sent back
// unchanged (instead of being overwritten with null on every save).
let preservedSalary = { min: null, max: null };

function setProfileStatus(text, state = "") {
    const status = $("profileStatus");
    status.textContent = text;
    status.className = state ? `status status--${state}` : "status";
}

function getProfilePayload() {
    const experience = $("experience").value;

    return {
        full_name: $("fullName").value.trim(),
        skills: $("skills").value.split(",").map(s => s.trim()).filter(Boolean),
        experience_years: experience === "" ? null : Number(experience),
        education: $("education").value.trim() || null,
        location: $("location").value.trim() || null,
        preferred_work_mode: $("workMode").value || null,
        preferred_employment_type: $("employmentType").value || null,
        expected_salary_min: preservedSalary.min,
        expected_salary_max: preservedSalary.max
    };
}

function fillProfileForm(profile) {
    $("fullName").value = profile.full_name || "";
    $("skills").value = (profile.skills || []).join(", ");
    $("experience").value = profile.experience_years ?? "";
    $("education").value = profile.education || "";
    $("location").value = profile.location || "";
    $("workMode").value = profile.preferred_work_mode || "";
    $("employmentType").value = profile.preferred_employment_type || "";
    preservedSalary = {
        min: profile.expected_salary_min ?? null,
        max: profile.expected_salary_max ?? null
    };
}

async function loadProfile() {
    try {
        const profile = await apiRequest("/candidates/profile");
        fillProfileForm(profile);
        setProfileStatus("Profile loaded", "ok");
    } catch (error) {
        setProfileStatus("Create your profile", "pending");
    }
}

$("profileForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    const button = $("saveProfileBtn");
    button.disabled = true;
    button.textContent = "Saving...";

    try {
        const profile = getProfilePayload();

        // Assumes the backend uses POST for creating/updating a profile.
        await apiRequest("/candidates/profile", {
            method: "POST",
            body: JSON.stringify(profile)
        });

        showMessage("profileMessage", "Profile saved successfully!", "success");
        setProfileStatus("Profile saved", "ok");
    } catch (error) {
        showMessage("profileMessage", error.message, "error");
    } finally {
        button.disabled = false;
        button.textContent = "Save Profile";
    }
});


// ------------------------------
// Job Analysis
// ------------------------------

$("analyzeBtn").addEventListener("click", async () => {
    const description = $("jobDescription").value.trim();

    if (!description) {
        showMessage("analyzeMessage", "Please paste a job description.", "error");
        return;
    }

    const button = $("analyzeBtn");
    button.disabled = true;
    $("analyzeBtnText").textContent = "Extracting job details...";
    showMessage("analyzeMessage", "Step 1/2: Extracting job information...");

    try {
        // STEP 1: Extract information from the raw job description.
        const extractedJob = await apiRequest("/jobs/extract", {
            method: "POST",
            body: JSON.stringify({
                job_description: description
            })
        });

        // STEP 2: Match extracted job information with candidate profile.
        $("analyzeBtnText").textContent = "Checking compatibility...";
        showMessage("analyzeMessage", "Step 2/2: Calculating compatibility...");

        const result = await apiRequest("/jobs/analyze", {
            method: "POST",
            body: JSON.stringify(extractedJob)
        });

        // STEP 3: Display results.
        renderResults(result);
        renderExtractionIndicator(extractedJob, result);

        $("results").classList.remove("hidden");
        $("results").scrollIntoView({ behavior: "smooth" });

        showMessage(
            "analyzeMessage",
            "Job analysis completed successfully!",
            "success"
        );

    } catch (error) {
        console.error("JobFit analysis error:", error);

        showMessage(
            "analyzeMessage",
            error.message,
            "error"
        );

    } finally {
        button.disabled = false;
        $("analyzeBtnText").textContent = "Analyze Job →";
    }
});


// ------------------------------
// Results Rendering
// ------------------------------

function renderResults(data) {
    const job = data.job_overview || {};
    const requirements = data.requirements || {};
    const compatibility = data.compatibility || {};

    // Compatibility score
    const score = Number(
    compatibility.overall_match_percentage ?? 0
        );

    $("scoreValue").textContent = score.toFixed(1);
    $("scoreBar").style.width = `${Math.max(0, Math.min(100, score))}%`;

    $("scoreDescription").textContent =
        score >= 75 ? "Strong match for this opportunity." :
        score >= 50 ? "Moderate match. Some areas need improvement." :
        "There are several areas you may need to work on.";

    const scorePanel = $("scoreBar").closest(".score-panel");
    if (scorePanel) {
        scorePanel.dataset.tier = score >= 75 ? "high" : score >= 50 ? "mid" : "low";
    }

    // Key gaps
    const gaps = compatibility.key_gaps || [];
    const gapsList = $("gapsList");
    gapsList.innerHTML = "";

    if (gaps.length === 0) {
        const li = document.createElement("li");
        li.textContent = "No major gaps identified.";
        li.className = "gap-none";
        gapsList.appendChild(li);
    } else {
        gaps.forEach(gap => {
            const li = document.createElement("li");
            li.textContent = typeof gap === "string"
    ? gap
    : gap.message || gap.description || gap.requirement || "Unknown gap";
            gapsList.appendChild(li);
        });
    }

    // Job overview
    $("jobTitle").textContent = job.job_title || "Job opportunity";
    $("companyName").textContent = job.company_name || "Company not specified";

    const info = [
        ["Location", job.location],
        ["Salary", job.salary],
        ["Experience", job.experience],
        ["Education", job.education],
        ["Work Mode", job.work_mode],
        ["Employment", job.employment_type],
        ["Vacancies", job.vacancies]
    ];

    const infoContainer = $("jobInfo");
    infoContainer.innerHTML = "";

    info.forEach(([label, value]) => {
        if (value === null || value === undefined || value === "") return;

        const item = document.createElement("div");
        item.className = "info-item";

        const title = document.createElement("span");
        title.textContent = label;

        const content = document.createElement("strong");
        content.textContent = value;

        item.append(title, content);
        infoContainer.appendChild(item);
    });

    // Benefits
    renderChips("benefitsList", job.benefits || []);

    // Required skills
    renderChips("skillsList", requirements.skills || []);

    // Responsibilities
    const responsibilityList = $("responsibilitiesList");
    responsibilityList.innerHTML = "";

    (requirements.responsibilities || []).forEach(item => {
        const li = document.createElement("li");
        li.textContent = item;
        responsibilityList.appendChild(li);
    });
}

function renderChips(elementId, items) {
    const container = $(elementId);
    container.innerHTML = "";

    if (!items.length) {
        container.textContent = "Not specified";
        return;
    }

    items.forEach(item => {
        const chip = document.createElement("span");
        chip.className = "chip";
        chip.textContent = item;
        container.appendChild(chip);
    });
}

// ------------------------------
// Extraction Indicator (Regex vs LLM)
// ------------------------------
// Percentages are only shown when the API response carries real source
// attribution. Nothing is estimated. Supported shapes (inside one of the
// metadata containers listed below, on the extract or analyze response):
//   1) per-field sources:  { "job_title": "regex", "skills": "llm", ... }
//                          or [{ field: "...", source: "regex" }, ...]
//   2) explicit counts:    { regex: 12, llm: 5 } / { regex_count, llm_count }
//                          / { regex_fields: [...], llm_fields: [...] }
// If none is found, the badges show "—" and are ready for future metadata.

const SOURCE_METADATA_KEYS = [
    "extraction_metadata", "extraction_sources", "extraction_source",
    "extraction_info", "extraction_stats", "field_sources",
    "sources", "metadata"
];

function classifySource(value) {
    if (value && typeof value === "object") {
        value = value.source ?? value.method ?? value.extractor;
    }
    if (typeof value !== "string") return null;

    const v = value.toLowerCase();
    const hasRegex = v.includes("regex");
    const hasLlm = v.includes("llm");

    if (hasRegex === hasLlm) return null; // neither, or ambiguous ("hybrid")
    return hasRegex ? "regex" : "llm";
}

function readCount(container, names) {
    for (const name of names) {
        const value = container[name];
        if (Array.isArray(value)) return value.length;
        if (typeof value === "number" && Number.isFinite(value) && value >= 0) return value;
    }
    return undefined;
}

function countSources(container, depth = 0) {
    if (!container || typeof container !== "object") return null;

    const counts = { regex: 0, llm: 0 };
    const tally = (item) => {
        const kind = classifySource(item);
        if (kind) counts[kind] += 1;
    };

    if (Array.isArray(container)) {
        container.forEach(tally);
    } else {
        const regex = readCount(container, ["regex", "regex_count", "regex_fields", "regex_percentage", "regex_percent"]);
        const llm = readCount(container, ["llm", "llm_count", "llm_fields", "llm_percentage", "llm_percent"]);

        if (regex !== undefined && llm !== undefined) {
            counts.regex = regex;
            counts.llm = llm;
        } else {
            Object.values(container).forEach(tally);
        }
    }

    if (counts.regex + counts.llm > 0) return counts;

    if (depth < 1 && !Array.isArray(container)) {
        for (const key of SOURCE_METADATA_KEYS) {
            const nested = countSources(container[key], depth + 1);
            if (nested) return nested;
        }
    }
    return null;
}


function getExtractionContribution(...responses) {
    for (const response of responses) {
        if (!response || typeof response !== "object") continue;

        // Check the actual backend response first.
        const regexCount = response.regex_fields_count;
        const llmCount = response.llm_fields_count;

        if (
            Number.isFinite(regexCount) &&
            Number.isFinite(llmCount) &&
            regexCount >= 0 &&
            llmCount >= 0 &&
            regexCount + llmCount > 0
        ) {
            return {
                regex: regexCount,
                llm: llmCount
            };
        }

        // Also support nested metadata for future compatibility.
        for (const key of SOURCE_METADATA_KEYS) {
            const counts = countSources(response[key]);
            if (counts) return counts;
        }
    }

    return null;
}

function renderExtractionIndicator(extractedJob, analysisResult) {
    try {
        const counts = getExtractionContribution(extractedJob, analysisResult);
        const regexBadge = $("regexBadge");
        const llmBadge = $("llmBadge");
        const group = $("extractionBadges");

        if (!counts) {
            $("regexPercent").textContent = "—";
            $("llmPercent").textContent = "—";
            regexBadge.classList.add("is-pending");
            llmBadge.classList.add("is-pending");
            group.title = "Source attribution is not available in the extraction response yet.";
            return;
        }

        const total = counts.regex + counts.llm;
        const regexPercent = Math.round((counts.regex / total) * 100);
        const llmPercent = 100 - regexPercent;

        $("regexPercent").textContent = `${regexPercent}%`;
        $("llmPercent").textContent = `${llmPercent}%`;
        regexBadge.classList.remove("is-pending");
        llmBadge.classList.remove("is-pending");
        group.title = "Share of extracted details attributed to each extraction method.";
    } catch (error) {
        console.warn("JobFit: could not render extraction indicator", error);
    }
}

// ------------------------------
// Navigation: highlight the current section
// ------------------------------

function initNavHighlight() {
    if (!("IntersectionObserver" in window)) return;

    const links = Array.from(document.querySelectorAll(".navbar nav a"));
    const targets = { profile: "#profile", analyzer: "#analyzer", results: "#analyzer" };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            const href = targets[entry.target.id];
            links.forEach((link) => {
                const active = link.getAttribute("href") === href;
                link.classList.toggle("is-active", active);
                if (active) link.setAttribute("aria-current", "true");
                else link.removeAttribute("aria-current");
            });
        });
    }, { rootMargin: "-35% 0px -55% 0px" });

    Object.keys(targets).forEach((id) => {
        const section = document.getElementById(id);
        if (section) observer.observe(section);
    });
}

initNavHighlight();

// Load the saved profile when the page opens.
loadProfile();
