document.addEventListener("DOMContentLoaded", () => {
  let selectedFile = null;
  let activeConversationId = null;
  let currentAnalysis = null;
  const MAX_FILE_BYTES = 15 * 1024 * 1024;

  // Navbar mobile menu
  const navToggle = document.getElementById("navToggle");
  const navMenu = document.getElementById("navMenu");
  if (navToggle && navMenu) {
    navToggle.addEventListener("click", () => navMenu.classList.toggle("open"));
    navMenu.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => navMenu.classList.remove("open"));
    });
  }

  // Upload Elements
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("fileInput");
  const browseBtn = document.getElementById("browseBtn");
  const replaceBtn = document.getElementById("replaceBtn");
  const removeBtn = document.getElementById("removeBtn");
  const uploadPlaceholder = document.getElementById("uploadPlaceholder");
  const previewContainer = document.getElementById("previewContainer");
  const imagePreview = document.getElementById("imagePreview");
  const fileMeta = document.getElementById("fileMeta");
  const uploadError = document.getElementById("uploadError");

  // Analysis Elements
  const initialQuestionInput = document.getElementById("initialQuestionInput");
  const analyzeBtn = document.getElementById("analyzeBtn");
  const analyzeLoading = document.getElementById("analyzeLoading");
  const analyzeErrorBanner = document.getElementById("analyzeErrorBanner");
  const analyzeErrorText = document.getElementById("analyzeErrorText");
  const retryAnalyzeBtn = document.getElementById("retryAnalyzeBtn");

  // Teacher-Style Results Elements
  const resultsDashboard = document.getElementById("resultsDashboard");
  const resultDiagramTitle = document.getElementById("resultDiagramTitle");
  const resultDiagramType = document.getElementById("resultDiagramType");
  const resultClarityBadge = document.getElementById("resultClarityBadge");
  const resultUserQuestionBox = document.getElementById("resultUserQuestionBox");
  const resultUserQuestionAnswer = document.getElementById("resultUserQuestionAnswer");

  const secAboutText = document.getElementById("secAboutText");
  const secHowToReadText = document.getElementById("secHowToReadText");
  const uncertaintiesList = document.getElementById("uncertaintiesList");
  const componentsList = document.getElementById("componentsList");
  const connectionsList = document.getElementById("connectionsList");
  const workingStepsList = document.getElementById("workingStepsList");
  const secRealWorldText = document.getElementById("secRealWorldText");
  const technicalTermsList = document.getElementById("technicalTermsList");
  const importantPointsList = document.getElementById("importantPointsList");
  const vivaCard = document.getElementById("vivaCard");
  const revisionSummaryBox = document.getElementById("revisionSummaryBox");
  const revisionSummaryText = document.getElementById("revisionSummaryText");
  const vivaQuestionsList = document.getElementById("vivaQuestionsList");
  const secConclusionText = document.getElementById("secConclusionText");

  // Chat Elements
  const chatMessages = document.getElementById("chatMessages");
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const askBtn = document.getElementById("askBtn");
  const chatLoading = document.getElementById("chatLoading");
  const chatError = document.getElementById("chatError");

  // Study Notes Elements
  const generateNotesBtn = document.getElementById("generateNotesBtn");
  const downloadPdfBtn = document.getElementById("downloadPdfBtn");
  const notesError = document.getElementById("notesError");
  const notesStatus = document.getElementById("notesStatus");
  const notesPreviewBox = document.getElementById("notesPreviewBox");

  // Safe DOM Helper (prevents raw HTML/script execution)
  function createEl(tag, className, textContent) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (textContent !== undefined && textContent !== null) {
      el.textContent = String(textContent);
    }
    return el;
  }

  function createQaRow(label, text) {
    const p = createEl("p", "component-qa-row");
    const strong = createEl("span", "component-qa-label", `${label}: `);
    p.appendChild(strong);
    p.appendChild(document.createTextNode(text || "Not clearly explained in the diagram."));
    return p;
  }

  function showUploadError(message) {
    uploadError.textContent = message;
    uploadError.classList.remove("hidden");
  }

  function clearUploadError() {
    uploadError.textContent = "";
    uploadError.classList.add("hidden");
  }

  function getSelectedMode() {
    const checked = document.querySelector('input[name="mode"]:checked');
    return checked ? checked.value : "beginner";
  }

  function handleSelectedFile(file) {
    clearUploadError();
    if (!file) return;

    const lowerName = file.name.toLowerCase();
    const validExtension =
      lowerName.endsWith(".jpg") || lowerName.endsWith(".jpeg") || lowerName.endsWith(".png");
    const validMime = ["image/jpeg", "image/png"].includes(file.type);

    if (!validExtension && !validMime) {
      showUploadError("Unsupported file format. Please upload a JPG, JPEG, or PNG image.");
      return;
    }

    if (file.size === 0) {
      showUploadError("The selected file is empty.");
      return;
    }

    if (file.size > MAX_FILE_BYTES) {
      showUploadError("Image exceeds the 15 MB limit. Please choose a smaller diagram.");
      return;
    }

    selectedFile = file;

    const reader = new FileReader();
    reader.onload = (e) => {
      imagePreview.src = e.target.result;
      const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
      fileMeta.textContent = `${file.name} (${sizeMb} MB)`;
      uploadPlaceholder.classList.add("hidden");
      previewContainer.classList.remove("hidden");
    };
    reader.readAsDataURL(file);
  }

  function removeUploadedImage() {
    selectedFile = null;
    fileInput.value = "";
    imagePreview.removeAttribute("src");
    fileMeta.textContent = "";
    previewContainer.classList.add("hidden");
    uploadPlaceholder.classList.remove("hidden");
    clearUploadError();
  }

  browseBtn.addEventListener("click", () => fileInput.click());
  replaceBtn.addEventListener("click", () => fileInput.click());
  removeBtn.addEventListener("click", removeUploadedImage);

  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      handleSelectedFile(e.target.files[0]);
    }
  });

  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("drag-over");
  });

  dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("drag-over");
  });

  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("drag-over");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleSelectedFile(e.dataTransfer.files[0]);
    }
  });

  // Render All 9 Teacher-Style Educational Sections
  function renderAnalysisResults(analysis, mode) {
    currentAnalysis = analysis;

    resultDiagramTitle.textContent = analysis.diagram_title || "Diagram Lesson";
    resultDiagramType.textContent = analysis.diagram_type || "Technical Diagram";
    resultClarityBadge.textContent = `Clarity: ${analysis.image_clarity || "Mostly Clear"}`;

    // Optional student question
    if (analysis.user_question_answer && analysis.user_question_answer.trim()) {
      resultUserQuestionAnswer.textContent = analysis.user_question_answer;
      resultUserQuestionBox.classList.remove("hidden");
    } else {
      resultUserQuestionBox.classList.add("hidden");
    }

    // Section 1: What Is This Diagram About?
    secAboutText.textContent =
      analysis.what_is_this_about ||
      "This diagram shows how different parts of a system work together.";

    // Section 2: Understanding the Diagram + Honest Clarity Notes
    secHowToReadText.textContent =
      analysis.how_to_read ||
      "Start at the beginning shape and follow each connecting arrow to see how the process moves.";

    uncertaintiesList.innerHTML = "";
    const uncertainties = analysis.uncertainties || [];
    if (uncertainties.length === 0) {
      uncertaintiesList.appendChild(
        createEl("li", "", "All major labels and arrows in this image appear clear.")
      );
    } else {
      uncertainties.forEach((note) => {
        uncertaintiesList.appendChild(createEl("li", "", note));
      });
    }

    // Section 3: Explanation of Each Component
    componentsList.innerHTML = "";
    const components = analysis.components || [];
    if (components.length === 0) {
      componentsList.appendChild(
        createEl(
          "p",
          "muted-text",
          "Individual components could not be clearly separated from this image. Try uploading a sharper photo."
        )
      );
    } else {
      components.forEach((comp) => {
        const card = createEl("div", "component-teacher-card");

        const header = createEl("div", "component-header");
        header.appendChild(createEl("div", "component-title", comp.name || "Component"));
        header.appendChild(
          createEl(
            "span",
            "component-label-pill",
            `Label in image: ${comp.visible_label || "Not clearly readable"}`
          )
        );
        card.appendChild(header);

        card.appendChild(createQaRow("1. What is it?", comp.what_is_it));
        card.appendChild(createQaRow("2. What does it do?", comp.what_does_it_do));
        card.appendChild(createQaRow("3. Why is it used?", comp.why_used));
        card.appendChild(createQaRow("4. How does it work?", comp.how_it_works));
        card.appendChild(createQaRow("5. How is it connected?", comp.how_connected));

        if (comp.clarity_note) {
          card.appendChild(createEl("div", "component-clarity-note", comp.clarity_note));
        }
        componentsList.appendChild(card);
      });
    }

    // Section 4: Connections Between Components
    connectionsList.innerHTML = "";
    const connections = analysis.connections || [];
    if (connections.length === 0) {
      connectionsList.appendChild(
        createEl(
          "p",
          "muted-text",
          "No clear connections could be read reliably from this image."
        )
      );
    } else {
      connections.forEach((conn) => {
        const row = createEl("div", "connection-row");
        row.appendChild(createEl("div", "connection-title", conn.title || "Component Connection"));
        row.appendChild(createEl("p", "teacher-paragraph", conn.explanation || ""));
        connectionsList.appendChild(row);
      });
    }

    // Section 5: How Does the Complete Diagram Work?
    workingStepsList.innerHTML = "";
    const steps = analysis.working_steps || [];
    if (steps.length === 0) {
      workingStepsList.appendChild(
        createEl(
          "p",
          "muted-text",
          "The full step-by-step flow could not be determined clearly from this image."
        )
      );
    } else {
      steps.forEach((step, idx) => {
        const row = createEl("div", "step-lesson-row");
        row.appendChild(
          createEl("div", "step-lesson-title", step.step_title || `Step ${idx + 1}`)
        );
        row.appendChild(createEl("p", "teacher-paragraph", step.description || ""));
        workingStepsList.appendChild(row);
      });
    }

    // Section 6: Real-World Example
    secRealWorldText.textContent =
      analysis.real_world_example ||
      "Ask DiagramIQ below for an everyday example matching this diagram.";

    // Section 7: Important Terms and Their Meanings
    technicalTermsList.innerHTML = "";
    const terms = analysis.technical_terms || [];
    if (terms.length === 0) {
      technicalTermsList.appendChild(
        createEl("p", "muted-text", "No special technical terms needed for this diagram.")
      );
    } else {
      terms.forEach((item) => {
        const card = createEl("div", "term-card");
        card.appendChild(createEl("div", "term-word", item.term || ""));
        card.appendChild(createEl("p", "term-meaning", item.simple_meaning || ""));
        card.appendChild(
          createEl("p", "term-importance", `Why it matters here: ${item.why_important || ""}`)
        );
        technicalTermsList.appendChild(card);
      });
    }

    // Section 8: Important Points to Remember
    importantPointsList.innerHTML = "";
    const points = analysis.important_points || [];
    if (points.length === 0) {
      importantPointsList.appendChild(
        createEl("li", "", "Focus on understanding each component's role and the order of steps.")
      );
    } else {
      points.forEach((pt) => {
        importantPointsList.appendChild(createEl("li", "", pt));
      });
    }

    // Viva Questions & Revision Summary
    if (mode === "viva" && analysis.revision_summary) {
      revisionSummaryText.textContent = analysis.revision_summary;
      revisionSummaryBox.classList.remove("hidden");
    } else {
      revisionSummaryBox.classList.add("hidden");
    }

    vivaQuestionsList.innerHTML = "";
    const viva = analysis.viva_questions || [];
    if (viva.length === 0) {
      vivaCard.classList.add("hidden");
    } else {
      vivaCard.classList.remove("hidden");
      viva.forEach((vq, idx) => {
        const row = createEl("div", "viva-row");
        row.appendChild(createEl("div", "viva-q", `Question ${idx + 1}: ${vq.question || ""}`));
        row.appendChild(createEl("div", "viva-a", `Answer: ${vq.answer || ""}`));
        vivaQuestionsList.appendChild(row);
      });
    }

    // Section 9: Conclusion
    secConclusionText.textContent =
      analysis.conclusion ||
      "Understanding each component and how information flows between them makes the whole diagram easy to remember.";

    // Reset Notes & Chat for the newly analyzed diagram
    notesPreviewBox.classList.add("hidden");
    notesPreviewBox.innerHTML = "";
    notesStatus.classList.add("hidden");
    notesError.classList.add("hidden");

    chatMessages.innerHTML = "";
    appendChatMessage(
      "ai",
      "DiagramIQ Teacher",
      "I have explained your diagram above! Feel free to ask me to simplify any section, explain an arrow, or give you exam practice."
    );

    const askedQuestion = initialQuestionInput.value.trim();
    if (askedQuestion && analysis.user_question_answer) {
      appendChatMessage("user", "You", askedQuestion);
      appendChatMessage("ai", "DiagramIQ Teacher", analysis.user_question_answer);
    }

    resultsDashboard.classList.remove("hidden");
    resultsDashboard.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  // Analyze Diagram Request
  async function analyzeDiagram() {
    analyzeErrorBanner.classList.add("hidden");
    clearUploadError();

    if (!selectedFile) {
      showUploadError("Please upload a JPG or PNG technical diagram first.");
      return;
    }

    const mode = getSelectedMode();
    const question = initialQuestionInput.value.trim();

    const formData = new FormData();
    formData.append("image", selectedFile);
    formData.append("mode", mode);
    formData.append("question", question);

    analyzeBtn.disabled = true;
    analyzeLoading.classList.remove("hidden");

    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      if (!response.ok || !data.success) {
        throw new Error(data.error || "Could not analyze this diagram. Please click Retry.");
      }

      activeConversationId = data.conversation_id;
      renderAnalysisResults(data.analysis, mode);
    } catch (err) {
      analyzeErrorText.textContent =
        err.message || "Something went wrong while analyzing the diagram. Please click Retry.";
      analyzeErrorBanner.classList.remove("hidden");
    } finally {
      analyzeBtn.disabled = false;
      analyzeLoading.classList.add("hidden");
    }
  }

  analyzeBtn.addEventListener("click", analyzeDiagram);
  retryAnalyzeBtn.addEventListener("click", analyzeDiagram);

  // Ask DiagramIQ Follow-Up Chat
  function appendChatMessage(type, author, text) {
    const msgBox = createEl("div", `chat-msg ${type === "user" ? "user-msg" : "ai-msg"}`);
    msgBox.appendChild(createEl("div", "msg-author", author));
    msgBox.appendChild(createEl("div", "msg-body", text));
    chatMessages.appendChild(msgBox);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  async function sendFollowupQuestion(questionText) {
    chatError.classList.add("hidden");
    const cleanQ = questionText.trim();
    if (!cleanQ) return;

    if (!activeConversationId) {
      chatError.textContent = "Please upload and analyze a diagram before asking questions.";
      chatError.classList.remove("hidden");
      return;
    }

    appendChatMessage("user", "You", cleanQ);
    chatInput.value = "";
    askBtn.disabled = true;
    chatLoading.classList.remove("hidden");

    try {
      const response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          conversation_id: activeConversationId,
          question: cleanQ,
          mode: getSelectedMode(),
        }),
      });

      const data = await response.json();
      if (!response.ok || !data.success) {
        throw new Error(data.error || "Could not answer right now. Please try again.");
      }

      appendChatMessage("ai", "DiagramIQ Teacher", data.answer);
    } catch (err) {
      chatError.textContent = err.message || "Error communicating with the server.";
      chatError.classList.remove("hidden");
    } finally {
      askBtn.disabled = false;
      chatLoading.classList.add("hidden");
    }
  }

  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    sendFollowupQuestion(chatInput.value);
  });

  document.querySelectorAll(".quick-prompt-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = btn.getAttribute("data-question") || "";
      chatInput.value = q;
      sendFollowupQuestion(q);
    });
  });

  // Study Notes Preview (Teacher-friendly format)
  generateNotesBtn.addEventListener("click", () => {
    notesError.classList.add("hidden");
    if (!currentAnalysis) {
      notesError.textContent = "Analyze a diagram first to generate study notes.";
      notesError.classList.remove("hidden");
      return;
    }

    notesPreviewBox.innerHTML = "";

    const addSection = (heading, bodyText) => {
      const block = createEl("div");
      block.appendChild(createEl("h4", "", heading));
      block.appendChild(createEl("p", "muted-text", bodyText));
      notesPreviewBox.appendChild(block);
    };

    addSection(
      "Title & Category",
      `${currentAnalysis.diagram_title} (${currentAnalysis.diagram_type})`
    );
    addSection("1. What Is This Diagram About?", currentAnalysis.what_is_this_about || "");
    addSection("2. Understanding the Diagram", currentAnalysis.how_to_read || "");

    const compSummary = (currentAnalysis.components || [])
      .map((c) => `${c.name}: ${c.what_is_it} ${c.what_does_it_do}`)
      .join("\n\n");
    addSection("3. Components", compSummary || "No components extracted.");

    const connSummary = (currentAnalysis.connections || [])
      .map((c) => `${c.title}: ${c.explanation}`)
      .join("\n\n");
    addSection("4. Connections", connSummary || "No connections extracted.");

    const stepsSummary = (currentAnalysis.working_steps || [])
      .map((s) => `${s.step_title}: ${s.description}`)
      .join("\n\n");
    addSection("5. How It Works Step by Step", stepsSummary || "No steps extracted.");

    addSection("6. Real-World Example", currentAnalysis.real_world_example || "");

    const termsSummary = (currentAnalysis.technical_terms || [])
      .map((t) => `${t.term}: ${t.simple_meaning}`)
      .join("\n");
    addSection("7. Important Terms", termsSummary || "None listed.");

    const pointsSummary = (currentAnalysis.important_points || [])
      .map((p, i) => `${i + 1}. ${p}`)
      .join("\n");
    addSection("8. Important Points to Remember", pointsSummary || "");

    addSection("9. Conclusion", currentAnalysis.conclusion || "");

    notesPreviewBox.classList.remove("hidden");
    notesStatus.textContent = "Study notes ready! Click Download PDF to save them offline.";
    notesStatus.classList.remove("hidden");
  });

  // Download PDF Notes
  downloadPdfBtn.addEventListener("click", async () => {
    notesError.classList.add("hidden");
    notesStatus.classList.add("hidden");

    if (!currentAnalysis && !activeConversationId) {
      notesError.textContent = "Analyze a diagram first before downloading PDF notes.";
      notesError.classList.remove("hidden");
      return;
    }

    downloadPdfBtn.disabled = true;
    const originalText = downloadPdfBtn.textContent;
    downloadPdfBtn.textContent = "Creating PDF...";

    try {
      const response = await fetch("/api/generate-notes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          conversation_id: activeConversationId,
          analysis: currentAnalysis,
        }),
      });

      if (!response.ok) {
        let errorMessage = "Failed to generate PDF notes.";
        try {
          const errData = await response.json();
          if (errData.error) errorMessage = errData.error;
        } catch (_) {}
        throw new Error(errorMessage);
      }

      const blob = await response.blob();
      const downloadUrl = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = downloadUrl;
      a.download = "DiagramIQ_Study_Notes.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(downloadUrl);

      notesStatus.textContent = "PDF downloaded successfully!";
      notesStatus.classList.remove("hidden");
    } catch (err) {
      notesError.textContent = err.message || "PDF download failed.";
      notesError.classList.remove("hidden");
    } finally {
      downloadPdfBtn.disabled = false;
      downloadPdfBtn.textContent = originalText;
    }
  });
});