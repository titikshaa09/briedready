const requirementInput = document.getElementById("requirementInput");
const analyzeButton = document.getElementById("analyzeButton");
const characterCount = document.getElementById("characterCount");
const statusMessage = document.getElementById("statusMessage");
const resultsSection = document.getElementById("resultsSection");

let currentQuestions = [];

requirementInput.addEventListener("input", () => {
    characterCount.textContent =
        `${requirementInput.value.length} / 10,000 characters`;
});

analyzeButton.addEventListener("click", analyzeRequirement);
document.getElementById("copyBriefButton").addEventListener("click", copyBrief);
document.getElementById("copyQuestionsButton").addEventListener("click", copyQuestions);
document.getElementById("newBriefButton").addEventListener("click", startNewBrief);

async function analyzeRequirement() {
    const requirement = requirementInput.value;
    if (!requirement.trim()) {
        setStatus("Paste a client request to create a brief.", "error");
        requirementInput.focus();
        return;
    }

    analyzeButton.disabled = true;
    analyzeButton.textContent = "Creating brief...";
    setStatus("Reviewing the request and drafting your brief...", "working");
    resultsSection.hidden = true;

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ requirement })
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Brief generation failed.");
        }

        displayResults(data);
        setStatus("Draft brief created. Review and edit it before sharing.", "success");
        resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (error) {
        setStatus(error.message || "Could not create the brief. Please try again.", "error");
    } finally {
        analyzeButton.disabled = false;
        analyzeButton.innerHTML = 'Create project brief <span aria-hidden="true">→</span>';
    }
}

function displayResults(data) {
    const confirmed = Array.isArray(data.confirmed_requirements)
        ? data.confirmed_requirements : [];
    const unclear = Array.isArray(data.unclear_requirements)
        ? data.unclear_requirements : [];
    const missing = Array.isArray(data.missing_information)
        ? data.missing_information : [];

    document.getElementById("summaryText").textContent = data.summary || "";
    document.getElementById("resultStatus").textContent =
        (data.status || "draft").replaceAll("_", " ");
    document.getElementById("confirmedCount").textContent = confirmed.length;
    document.getElementById("unclearCount").textContent = unclear.length;
    document.getElementById("missingCount").textContent = missing.length;
    document.getElementById("projectOverview").value =
        data.project_overview || "Project overview to be confirmed with the client.";
    document.getElementById("definitionOfDone").value =
        data.definition_of_done ||
        "To be confirmed. The client must define measurable acceptance conditions.";

    renderEditableList("confirmedList", confirmed, item => item);
    renderEditableList("unclearList", unclear, item =>
        `${item.text} — ${item.reason}\nEvidence: “${item.evidence}”`);
    renderEditableList("missingList", missing, item =>
        `${item.topic} — ${item.reason}`);
    renderQuestions(data);

    const uncertainty = data.uncertainty || {};
    document.getElementById("uncertaintyLevel").textContent =
        uncertainty.level ? `Level: ${uncertainty.level}` : "";
    document.getElementById("uncertaintyReason").textContent =
        uncertainty.reason || "";

    const limitationsList = document.getElementById("limitationsList");
    limitationsList.replaceChildren();
    (data.limitations || []).forEach(limitation => {
        const item = document.createElement("li");
        item.textContent = limitation;
        limitationsList.appendChild(item);
    });

    resultsSection.hidden = false;
}

function renderEditableList(containerId, items, getText) {
    const container = document.getElementById(containerId);
    container.replaceChildren();

    if (!items.length) {
        const empty = document.createElement("p");
        empty.className = "empty-list-item";
        empty.textContent = "Nothing identified in this category.";
        container.appendChild(empty);
        return;
    }

    items.forEach(item => {
        const editor = document.createElement("textarea");
        editor.className = "editable-item";
        editor.rows = Math.max(2, Math.min(4, Math.ceil(getText(item).length / 75)));
        editor.value = getText(item);
        editor.setAttribute("aria-label", "Edit brief item");
        container.appendChild(editor);
    });
}

function renderQuestions(data) {
    const list = document.getElementById("questionsList");
    const emptyMessage = document.getElementById("noQuestionsMessage");
    list.replaceChildren();

    const questions = Array.isArray(data.prioritized_questions)
        ? data.prioritized_questions.map(item => ({
            question: item.question,
            priority: item.priority || "medium",
            related_to: item.related_to || ""
        }))
        : (data.findings || []).flatMap(finding =>
            (finding.clarification_questions || []).map(question => ({
                question,
                priority: "medium",
                related_to: finding.original_text || ""
            }))
        );
    const priorityOrder = { high: 0, medium: 1, low: 2 };
    currentQuestions = questions
        .filter(item => item.question)
        .sort((left, right) =>
            (priorityOrder[left.priority] ?? 1) - (priorityOrder[right.priority] ?? 1)
        );

    emptyMessage.hidden = currentQuestions.length > 0;
    currentQuestions.forEach((question, index) => {
        const row = document.createElement("li");
        row.className = "question-item";

        const number = document.createElement("span");
        number.className = "question-number";
        number.textContent = index + 1;

        const content = document.createElement("div");
        const text = document.createElement("p");
        text.className = "question-text";
        text.textContent = question.question;
        content.appendChild(text);

        if (question.related_to) {
            const context = document.createElement("span");
            context.className = "question-context";
            context.textContent = `Related to: ${question.related_to}`;
            content.appendChild(context);
        }

        const priority = document.createElement("span");
        priority.className = `priority-badge priority-${question.priority}`;
        priority.textContent = `${question.priority} priority`;
        row.append(number, content, priority);
        list.appendChild(row);
    });
}

async function copyBrief() {
    const sections = [
        ["1. Project Overview", document.getElementById("projectOverview").value],
        ["2. Confirmed Requirements", getEditedItems("confirmedList")],
        ["3. Unclear Requirements", getEditedItems("unclearList")],
        ["4. Missing Information", getEditedItems("missingList")],
        ["5. Definition of Done", document.getElementById("definitionOfDone").value]
    ];
    const brief = ["BriefReady — Project Brief", "Draft generated", ""]
        .concat(sections.flatMap(([title, value]) => [
            title,
            Array.isArray(value)
                ? (value.length ? value.map(item => `- ${item}`).join("\n") : "- None identified")
                : value.trim(),
            ""
        ]))
        .join("\n");
    await copyText(brief, "Brief copied.");
}

async function copyQuestions() {
    const text = currentQuestions.length
        ? [
            "BriefReady — Prioritized Client Questions",
            ...currentQuestions.map((item, index) =>
                `${index + 1}. [${item.priority.toUpperCase()}] ${item.question}` +
                (item.related_to ? ` (Related to: ${item.related_to})` : "")
            )
        ].join("\n")
        : "No clarification questions were generated.";
    await copyText(text, "Questions copied.");
}

function getEditedItems(containerId) {
    return [...document.querySelectorAll(`#${containerId} .editable-item`)]
        .map(editor => editor.value.trim())
        .filter(Boolean);
}

async function copyText(text, successMessage) {
    try {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
        } else {
            const temporaryInput = document.createElement("textarea");
            temporaryInput.value = text;
            temporaryInput.style.position = "fixed";
            temporaryInput.style.opacity = "0";
            document.body.appendChild(temporaryInput);
            temporaryInput.select();
            const copied = document.execCommand("copy");
            temporaryInput.remove();
            if (!copied) {
                throw new Error("Clipboard access was denied by the browser.");
            }
        }
        setStatus(successMessage, "success");
    } catch (error) {
        setStatus(error.message || "Could not copy to clipboard.", "error");
    }
}

function startNewBrief() {
    requirementInput.value = "";
    characterCount.textContent = "0 / 10,000 characters";
    resultsSection.hidden = true;
    currentQuestions = [];
    setStatus("Ready for a new client request.", "working");
    requirementInput.focus();
    window.scrollTo({ top: 0, behavior: "smooth" });
}

function setStatus(message, kind) {
    statusMessage.textContent = message;
    statusMessage.dataset.kind = kind;
}
