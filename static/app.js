/**
 * AI Chat - Intelligent Assistant Frontend Application
 * Real-time SSE streaming, Gemini Flash integration, intent classification,
 * code syntax highlighting, history management, and custom settings.
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM References - Sidebar & Navigation
    const sidebar = document.getElementById('sidebar');
    const sidebarToggleBtn = document.getElementById('sidebar-toggle-btn');
    const sidebarCloseBtn = document.getElementById('sidebar-close-btn');
    const newChatBtn = document.getElementById('new-chat-btn');
    const historyToggleBtn = document.getElementById('history-toggle-btn');
    const settingsToggleBtn = document.getElementById('settings-toggle-btn');
    const recentChatsList = document.getElementById('recent-chats-list');
    const clearRecentMiniBtn = document.getElementById('clear-recent-mini-btn');
    const statusText = document.getElementById('status-text');
    const statusIndicator = document.getElementById('system-status-indicator');

    // DOM References - Header & Actions
    const clearChatBtn = document.getElementById('clear-chat-btn');
    const exportChatBtn = document.getElementById('export-chat-btn');
    const modelSelectorWrapper = document.getElementById('model-selector-wrapper');
    const modelSelectorBtn = document.getElementById('model-selector-btn');
    const modelSelectedName = document.getElementById('model-selected-name');
    const modelDropdownMenu = document.getElementById('model-dropdown-menu');

    // DOM References - Main Canvas & Messages
    const messagesContainer = document.getElementById('messages-container');
    const welcomeScreen = document.getElementById('welcome-screen');
    const chatMessages = document.getElementById('chat-messages');
    const typingIndicator = document.getElementById('typing-indicator');

    // DOM References - Input Area
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const stopBtn = document.getElementById('stop-btn');
    const charCounter = document.getElementById('char-counter');

    // DOM References - Modals
    const historyModal = document.getElementById('history-modal');
    const historyBackdrop = document.getElementById('history-backdrop');
    const closeHistoryModalBtn = document.getElementById('close-history-modal-btn');
    const clearAllHistoryBtn = document.getElementById('clear-all-history-btn');
    const historyModalList = document.getElementById('history-modal-list');

    const settingsModal = document.getElementById('settings-modal');
    const settingsBackdrop = document.getElementById('settings-backdrop');
    const closeSettingsModalBtn = document.getElementById('close-settings-modal-btn');
    const saveSettingsBtn = document.getElementById('save-settings-btn');
    const settingsModelSelect = document.getElementById('settings-model-select');
    const systemPromptInput = document.getElementById('system-prompt-input');
    const temperatureSlider = document.getElementById('temperature-slider');
    const tempValueLabel = document.getElementById('temp-value');
    const apiKeyOverrideInput = document.getElementById('api-key-override');

    // Toast
    const toast = document.getElementById('toast');

    // Application State
    let conversationHistory = [];
    let currentSessionId = generateSessionId();
    let isGenerating = false;
    let currentAbortController = null;
    let availableModels = [];

    // Settings State
    let appSettings = {
        model: localStorage.getItem('ai_selected_model') || 'gemini-3.5-flash',
        systemPrompt: localStorage.getItem('ai_system_prompt') || 'You are a helpful, smart, and friendly AI assistant.',
        temperature: parseFloat(localStorage.getItem('ai_temperature') || '0.7'),
        apiKey: localStorage.getItem('ai_api_key_override') || '',
    };

    // Configure Marked.js options
    if (window.marked) {
        marked.setOptions({
            gfm: true,
            breaks: true,
            headerIds: false,
            mangle: false,
        });
    }

    // Initialize Application
    init();

    async function init() {
        syncSettingsUI();
        setupEventListeners();
        renderRecentChatsList();
        await fetchAvailableModels();
        await checkBackendHealth();
    }

    function syncSettingsUI() {
        if (systemPromptInput) systemPromptInput.value = appSettings.systemPrompt;
        if (temperatureSlider) {
            temperatureSlider.value = appSettings.temperature;
            if (tempValueLabel) tempValueLabel.textContent = appSettings.temperature;
        }
        if (apiKeyOverrideInput) apiKeyOverrideInput.value = appSettings.apiKey;
    }

    // Event Listeners Registration
    function setupEventListeners() {
        // Sidebar & Main Buttons
        newChatBtn?.addEventListener('click', startNewChat);
        historyToggleBtn?.addEventListener('click', openHistoryModal);
        settingsToggleBtn?.addEventListener('click', openSettingsModal);
        clearChatBtn?.addEventListener('click', resetChatCanvas);
        exportChatBtn?.addEventListener('click', exportConversation);
        clearRecentMiniBtn?.addEventListener('click', clearAllHistory);

        sidebarToggleBtn?.addEventListener('click', toggleSidebar);
        sidebarCloseBtn?.addEventListener('click', closeSidebar);

        // Header Model Dropdown
        modelSelectorBtn?.addEventListener('click', (e) => {
            e.stopPropagation();
            toggleModelDropdown();
        });

        document.addEventListener('click', (e) => {
            if (!modelSelectorWrapper?.contains(e.target)) {
                closeModelDropdown();
            }
        });

        // Modals
        closeHistoryModalBtn?.addEventListener('click', closeHistoryModal);
        historyBackdrop?.addEventListener('click', closeHistoryModal);
        clearAllHistoryBtn?.addEventListener('click', clearAllHistory);

        closeSettingsModalBtn?.addEventListener('click', closeSettingsModal);
        settingsBackdrop?.addEventListener('click', closeSettingsModal);
        saveSettingsBtn?.addEventListener('click', saveSettings);

        temperatureSlider?.addEventListener('input', (e) => {
            if (tempValueLabel) tempValueLabel.textContent = e.target.value;
        });

        // Input Actions
        userInput?.addEventListener('input', handleInputResize);
        userInput?.addEventListener('keydown', handleInputKeydown);
        sendBtn?.addEventListener('click', sendMessage);
        stopBtn?.addEventListener('click', stopGeneration);

        // Starter Cards
        document.querySelectorAll('.starter-card').forEach((card) => {
            card.addEventListener('click', () => {
                const prompt = card.getAttribute('data-prompt');
                if (prompt) {
                    userInput.value = prompt;
                    handleInputResize();
                    sendMessage();
                }
            });
        });
    }

    // Model Management
    async function fetchAvailableModels() {
        try {
            const res = await fetch('/api/models');
            if (res.ok) {
                const data = await res.json();
                availableModels = data.models || [];
                renderModelSelector();
                renderSettingsModelSelect();
            }
        } catch (err) {
            console.warn('Could not fetch models:', err);
        }
    }

    function renderModelSelector() {
        if (!modelDropdownMenu) return;

        modelDropdownMenu.innerHTML = '';
        const currentModel = availableModels.find((m) => m.id === appSettings.model) || availableModels[0];

        if (currentModel && modelSelectedName) {
            modelSelectedName.textContent = currentModel.name;
        }

        availableModels.forEach((model) => {
            const item = document.createElement('div');
            item.className = `model-dropdown-item ${model.id === appSettings.model ? 'active' : ''}`;
            item.innerHTML = `
                <div class="model-item-top">
                    <span class="model-item-title">
                        <i class="fa-solid ${model.is_default ? 'fa-bolt' : 'fa-sparkles'}"></i>
                        ${escapeHtml(model.name)}
                    </span>
                    <span class="model-item-badge ${model.is_default ? 'primary' : ''}">${escapeHtml(model.badge)}</span>
                </div>
                <p class="model-item-desc">${escapeHtml(model.description)}</p>
            `;

            item.addEventListener('click', () => {
                selectModel(model.id);
                closeModelDropdown();
            });

            modelDropdownMenu.appendChild(item);
        });
    }

    function renderSettingsModelSelect() {
        if (!settingsModelSelect) return;
        settingsModelSelect.innerHTML = '';

        availableModels.forEach((model) => {
            const option = document.createElement('option');
            option.value = model.id;
            option.textContent = `${model.name} (${model.badge})`;
            if (model.id === appSettings.model) {
                option.selected = true;
            }
            settingsModelSelect.appendChild(option);
        });
    }

    function selectModel(modelId) {
        appSettings.model = modelId;
        localStorage.setItem('ai_selected_model', modelId);

        const modelObj = availableModels.find((m) => m.id === modelId);
        if (modelObj && modelSelectedName) {
            modelSelectedName.textContent = modelObj.name;
        }

        if (settingsModelSelect) {
            settingsModelSelect.value = modelId;
        }

        renderModelSelector();
        showToast(`Active model switched to ${modelObj ? modelObj.name : modelId}`);
    }

    function toggleModelDropdown() {
        modelDropdownMenu?.classList.toggle('hidden');
        modelSelectorBtn?.classList.toggle('open');
    }

    function closeModelDropdown() {
        modelDropdownMenu?.classList.add('hidden');
        modelSelectorBtn?.classList.remove('open');
    }

    // Backend Health Check
    async function checkBackendHealth() {
        try {
            const res = await fetch('/api/health');
            if (res.ok) {
                const data = await res.json();
                if (data.api_key_configured) {
                    if (statusText) statusText.textContent = `Connected · ${data.default_model}`;
                    const dot = statusIndicator?.querySelector('.status-dot');
                    if (dot) dot.className = 'status-dot online';
                } else {
                    if (statusText) statusText.textContent = 'API Key Missing (.env)';
                    const dot = statusIndicator?.querySelector('.status-dot');
                    if (dot) dot.className = 'status-dot offline';
                }
            }
        } catch {
            if (statusText) statusText.textContent = 'Server Offline';
            const dot = statusIndicator?.querySelector('.status-dot');
            if (dot) dot.className = 'status-dot offline';
        }
    }

    // Input Handling
    function handleInputResize() {
        userInput.style.height = 'auto';
        userInput.style.height = `${Math.min(userInput.scrollHeight, 160)}px`;

        const length = userInput.value.trim().length;
        if (charCounter) charCounter.textContent = length;
        if (sendBtn) sendBtn.disabled = length === 0 || isGenerating;
    }

    function handleInputKeydown(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (!sendBtn.disabled && !isGenerating) {
                sendMessage();
            }
        }
    }

    // Send Message & Stream Response
    async function sendMessage() {
        const text = userInput.value.trim();
        if (!text || isGenerating) return;

        welcomeScreen.classList.add('hidden');
        isGenerating = true;
        sendBtn.classList.add('hidden');
        stopBtn.classList.remove('hidden');

        userInput.value = '';
        handleInputResize();

        // Render user message bubble
        appendMessage('user', text);
        conversationHistory.push({ role: 'user', content: text });

        showTypingIndicator();

        const payload = {
            message: text,
            history: conversationHistory.slice(0, -1).map((msg) => ({
                role: msg.role === 'user' ? 'user' : 'model',
                content: msg.content,
            })),
            system_prompt: appSettings.systemPrompt,
            model: appSettings.model,
            temperature: appSettings.temperature,
            api_key: appSettings.apiKey || undefined,
        };

        currentAbortController = new AbortController();

        try {
            const response = await fetch('/api/chat/stream', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload),
                signal: currentAbortController.signal,
            });

            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(errData.error || `Server returned error (${response.status})`);
            }

            hideTypingIndicator();
            const { bubbleEl, wrapperEl } = createEmptyBotBubble();
            let fullResponseText = '';
            let detectedIntent = null;

            const reader = response.body.getReader();
            const decoder = new TextDecoder('utf-8');
            let buffer = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop() || '';

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const jsonStr = line.slice(6).trim();
                        if (!jsonStr) continue;

                        try {
                            const data = JSON.parse(jsonStr);

                            if (data.error) {
                                throw new Error(data.error);
                            }

                            if (data.meta && data.meta.intent) {
                                detectedIntent = data.meta.intent;
                                renderIntentTag(wrapperEl, detectedIntent);
                            }

                            if (data.text) {
                                fullResponseText += data.text;
                                updateBotBubbleContent(bubbleEl, fullResponseText);
                            }
                        } catch (e) {
                            if (e.message && !e.message.includes('JSON')) {
                                throw e;
                            }
                        }
                    }
                }
            }

            if (fullResponseText) {
                conversationHistory.push({ role: 'model', content: fullResponseText, intent: detectedIntent });
                saveCurrentSession();
                addMessageActions(wrapperEl, fullResponseText);
            } else {
                updateBotBubbleContent(bubbleEl, 'No response received from Gemini.');
            }
        } catch (err) {
            hideTypingIndicator();
            if (err.name === 'AbortError') {
                showToast('Generation stopped.');
            } else {
                console.error('Streaming error:', err);
                appendMessage('bot', `⚠️ **Error**: ${err.message || 'Failed to communicate with AI service.'}`);
            }
        } finally {
            isGenerating = false;
            currentAbortController = null;
            stopBtn.classList.add('hidden');
            sendBtn.classList.remove('hidden');
            handleInputResize();
        }
    }

    function stopGeneration() {
        if (currentAbortController) {
            currentAbortController.abort();
        }
    }

    // Message Rendering & UI Helpers
    function appendMessage(role, content, intent = null) {
        const row = document.createElement('div');
        row.className = `message-row ${role}`;

        const avatar = document.createElement('div');
        avatar.className = `avatar ${role}-avatar`;
        avatar.innerHTML = role === 'user'
            ? '<i class="fa-solid fa-user"></i>'
            : '<i class="fa-solid fa-wand-magic-sparkles"></i>';

        const wrapper = document.createElement('div');
        wrapper.className = 'message-bubble-wrapper';

        if (role === 'bot' && intent && intent !== 'general') {
            renderIntentTag(wrapper, intent);
        }

        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        bubble.innerHTML = renderMarkdown(content);

        wrapper.appendChild(bubble);
        if (role === 'bot') {
            addMessageActions(wrapper, content);
        }

        row.appendChild(avatar);
        row.appendChild(wrapper);

        chatMessages.appendChild(row);
        enhanceCodeBlocks(bubble);
        scrollToBottom();

        return bubble;
    }

    function createEmptyBotBubble() {
        const row = document.createElement('div');
        row.className = 'message-row bot';

        const avatar = document.createElement('div');
        avatar.className = 'avatar bot-avatar';
        avatar.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i>';

        const wrapper = document.createElement('div');
        wrapper.className = 'message-bubble-wrapper';

        const bubble = document.createElement('div');
        bubble.className = 'message-bubble';
        bubble.innerHTML = '<p>...</p>';

        wrapper.appendChild(bubble);
        row.appendChild(avatar);
        row.appendChild(wrapper);

        chatMessages.appendChild(row);
        scrollToBottom();

        return { bubbleEl: bubble, wrapperEl: wrapper };
    }

    function renderIntentTag(wrapper, intent) {
        if (!intent || intent === 'general' || wrapper.querySelector('.message-meta-tag')) return;

        const tag = document.createElement('span');
        tag.className = `message-meta-tag ${intent}`;

        const icons = {
            coding: 'fa-code',
            college_faq: 'fa-graduation-cap',
            reasoning: 'fa-brain',
            creative: 'fa-palette',
        };

        const labels = {
            coding: '⚡ Code Analysis',
            college_faq: '🎓 College FAQ',
            reasoning: '💡 Logical Reasoning',
            creative: '🎨 Creative Writing',
        };

        tag.innerHTML = `<i class="fa-solid ${icons[intent] || 'fa-sparkles'}"></i> ${labels[intent] || intent}`;
        wrapper.insertBefore(tag, wrapper.firstChild);
    }

    function addMessageActions(wrapper, text) {
        if (wrapper.querySelector('.message-actions')) return;

        const actions = document.createElement('div');
        actions.className = 'message-actions';
        actions.innerHTML = `
            <button class="msg-action-btn copy-msg-btn" title="Copy response text">
                <i class="fa-regular fa-copy"></i> Copy
            </button>
        `;

        actions.querySelector('.copy-msg-btn').addEventListener('click', () => {
            navigator.clipboard.writeText(text).then(() => showToast('Response copied to clipboard!'));
        });

        wrapper.appendChild(actions);
    }

    function updateBotBubbleContent(bubbleEl, text) {
        bubbleEl.innerHTML = renderMarkdown(text);
        enhanceCodeBlocks(bubbleEl);
        scrollToBottom();
    }

    function renderMarkdown(text) {
        if (!window.marked) return escapeHtml(text);
        return marked.parse(text);
    }

    function enhanceCodeBlocks(container) {
        if (window.Prism) {
            Prism.highlightAllUnder(container);
        }

        const preBlocks = container.querySelectorAll('pre');
        preBlocks.forEach((pre) => {
            if (pre.querySelector('.code-header')) return;

            const codeEl = pre.querySelector('code');
            let lang = 'code';
            if (codeEl) {
                const langClass = Array.from(codeEl.classList).find((c) => c.startsWith('language-'));
                if (langClass) lang = langClass.replace('language-', '');
            }

            const header = document.createElement('div');
            header.className = 'code-header';
            header.innerHTML = `
                <span>${lang}</span>
                <button class="copy-code-btn" title="Copy code snippet">
                    <i class="fa-regular fa-copy"></i>
                    <span>Copy</span>
                </button>
            `;

            const copyBtn = header.querySelector('.copy-code-btn');
            copyBtn.addEventListener('click', () => {
                const codeText = codeEl ? codeEl.innerText : pre.innerText;
                navigator.clipboard.writeText(codeText).then(() => {
                    copyBtn.innerHTML = '<i class="fa-solid fa-check"></i> <span>Copied!</span>';
                    showToast('Code snippet copied!');
                    setTimeout(() => {
                        copyBtn.innerHTML = '<i class="fa-regular fa-copy"></i> <span>Copy</span>';
                    }, 2000);
                });
            });

            pre.insertBefore(header, pre.firstChild);
        });
    }

    function showTypingIndicator() {
        typingIndicator.classList.remove('hidden');
        scrollToBottom();
    }

    function hideTypingIndicator() {
        typingIndicator.classList.add('hidden');
    }

    function scrollToBottom() {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    // Sidebar & Session Handlers
    function toggleSidebar() {
        if (window.innerWidth <= 768) {
            sidebar.classList.toggle('open');
        } else {
            sidebar.classList.toggle('collapsed');
        }
    }

    function closeSidebar() {
        sidebar.classList.remove('open');
    }

    function startNewChat() {
        resetChatCanvas();
        currentSessionId = generateSessionId();
        renderRecentChatsList();
        userInput.focus();
        if (window.innerWidth <= 768) closeSidebar();
        showToast('Started a new conversation');
    }

    function resetChatCanvas() {
        conversationHistory = [];
        chatMessages.innerHTML = '';
        welcomeScreen.classList.remove('hidden');
    }

    function saveCurrentSession() {
        if (conversationHistory.length === 0) return;

        const sessions = getSavedSessions();
        const firstUserMsg = conversationHistory.find((m) => m.role === 'user');
        const title = firstUserMsg
            ? firstUserMsg.content.length > 34
                ? firstUserMsg.content.substring(0, 34) + '...'
                : firstUserMsg.content
            : 'New Conversation';

        const sessionData = {
            id: currentSessionId,
            title: title,
            timestamp: new Date().toISOString(),
            formattedTime: formatTimestamp(new Date()),
            messages: conversationHistory,
        };

        const existingIdx = sessions.findIndex((s) => s.id === currentSessionId);
        if (existingIdx >= 0) {
            sessions[existingIdx] = sessionData;
        } else {
            sessions.unshift(sessionData);
        }

        localStorage.setItem('ai_chat_sessions', JSON.stringify(sessions));
        renderRecentChatsList();
    }

    function getSavedSessions() {
        try {
            const data = localStorage.getItem('ai_chat_sessions');
            return data ? JSON.parse(data) : [];
        } catch {
            return [];
        }
    }

    function renderRecentChatsList() {
        if (!recentChatsList) return;
        const sessions = getSavedSessions();
        recentChatsList.innerHTML = '';

        if (sessions.length === 0) {
            recentChatsList.innerHTML = `
                <div class="recent-chat-placeholder">
                    <i class="fa-regular fa-comments"></i>
                    <span>No saved chats yet</span>
                </div>
            `;
            return;
        }

        sessions.slice(0, 8).forEach((session) => {
            const item = document.createElement('div');
            item.className = `recent-chat-item ${session.id === currentSessionId ? 'active' : ''}`;
            item.title = session.title;
            item.innerHTML = `
                <div class="item-title">
                    <i class="fa-regular fa-message"></i>
                    <span>${escapeHtml(session.title)}</span>
                </div>
                <button class="delete-mini-btn" title="Delete chat">
                    <i class="fa-solid fa-xmark"></i>
                </button>
            `;

            item.addEventListener('click', (e) => {
                if (e.target.closest('.delete-mini-btn')) {
                    deleteSession(session.id);
                    return;
                }
                loadSession(session);
                if (window.innerWidth <= 768) closeSidebar();
            });

            recentChatsList.appendChild(item);
        });
    }

    function renderHistoryModalList() {
        const sessions = getSavedSessions();
        historyModalList.innerHTML = '';

        if (sessions.length === 0) {
            historyModalList.innerHTML = `
                <div class="recent-chat-placeholder">
                    <i class="fa-regular fa-comments"></i>
                    <span>No saved chat history yet.</span>
                </div>
            `;
            return;
        }

        sessions.forEach((session) => {
            const card = document.createElement('div');
            card.className = `history-card-item ${session.id === currentSessionId ? 'active' : ''}`;
            const timeStr = session.formattedTime || formatTimestamp(new Date(session.timestamp));

            card.innerHTML = `
                <div class="history-card-info">
                    <span class="history-card-title">${escapeHtml(session.title)}</span>
                    <span class="history-card-time">${timeStr}</span>
                </div>
                <button class="text-action-btn delete-btn" title="Delete chat">
                    <i class="fa-solid fa-trash-can"></i>
                </button>
            `;

            card.addEventListener('click', (e) => {
                if (e.target.closest('.delete-btn')) {
                    deleteSession(session.id);
                    return;
                }
                loadSession(session);
                closeHistoryModal();
            });

            historyModalList.appendChild(card);
        });
    }

    function loadSession(session) {
        currentSessionId = session.id;
        conversationHistory = session.messages || [];

        chatMessages.innerHTML = '';
        welcomeScreen.classList.add('hidden');

        conversationHistory.forEach((msg) => {
            appendMessage(msg.role === 'user' ? 'user' : 'bot', msg.content, msg.intent);
        });
        renderRecentChatsList();
    }

    function deleteSession(sessionId) {
        let sessions = getSavedSessions();
        sessions = sessions.filter((s) => s.id !== sessionId);
        localStorage.setItem('ai_chat_sessions', JSON.stringify(sessions));

        if (sessionId === currentSessionId) {
            startNewChat();
        }
        renderHistoryModalList();
        renderRecentChatsList();
        showToast('Chat removed from history');
    }

    function clearAllHistory() {
        if (confirm('Are you sure you want to delete all saved conversations?')) {
            localStorage.removeItem('ai_chat_sessions');
            startNewChat();
            renderHistoryModalList();
            renderRecentChatsList();
            showToast('All chat history cleared');
        }
    }

    function exportConversation() {
        if (conversationHistory.length === 0) {
            showToast('No active conversation to export!');
            return;
        }

        let markdownContent = `# AI Chat Export\nDate: ${new Date().toLocaleString()}\nModel: ${appSettings.model}\n\n---\n\n`;
        conversationHistory.forEach((msg) => {
            markdownContent += `### ${msg.role === 'user' ? 'User' : 'AI Assistant'}\n\n${msg.content}\n\n`;
        });

        const blob = new Blob([markdownContent], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `chat-export-${new Date().toISOString().slice(0, 10)}.md`;
        a.click();
        URL.revokeObjectURL(url);
        showToast('Conversation exported as Markdown file!');
    }

    // Modal Handlers
    function openHistoryModal() {
        renderHistoryModalList();
        historyModal?.classList.remove('hidden');
        historyBackdrop?.classList.remove('hidden');
    }

    function closeHistoryModal() {
        historyModal?.classList.add('hidden');
        historyBackdrop?.classList.add('hidden');
    }

    function openSettingsModal() {
        if (systemPromptInput) systemPromptInput.value = appSettings.systemPrompt;
        if (temperatureSlider) {
            temperatureSlider.value = appSettings.temperature;
            if (tempValueLabel) tempValueLabel.textContent = appSettings.temperature;
        }
        if (apiKeyOverrideInput) apiKeyOverrideInput.value = appSettings.apiKey;
        if (settingsModelSelect) settingsModelSelect.value = appSettings.model;

        settingsModal?.classList.remove('hidden');
        settingsBackdrop?.classList.remove('hidden');
    }

    function closeSettingsModal() {
        settingsModal?.classList.add('hidden');
        settingsBackdrop?.classList.add('hidden');
    }

    function saveSettings() {
        if (settingsModelSelect) {
            selectModel(settingsModelSelect.value);
        }

        appSettings.systemPrompt = systemPromptInput?.value.trim() || 'You are a helpful, smart, and friendly AI assistant.';
        appSettings.temperature = parseFloat(temperatureSlider?.value || '0.7');
        appSettings.apiKey = apiKeyOverrideInput?.value.trim() || '';

        localStorage.setItem('ai_system_prompt', appSettings.systemPrompt);
        localStorage.setItem('ai_temperature', appSettings.temperature.toString());
        localStorage.setItem('ai_api_key_override', appSettings.apiKey);

        closeSettingsModal();
        showToast('Settings saved successfully!');
    }

    // Utility & Toast Helpers
    function showToast(message) {
        if (!toast) return;
        toast.textContent = message;
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('hidden'), 2800);
    }

    function generateSessionId() {
        return 'session_' + Math.random().toString(36).substring(2, 11);
    }

    function formatTimestamp(dateObj) {
        const d = new Date(dateObj);
        return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) + ', ' + d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    function escapeHtml(str) {
        if (!str) return '';
        return str
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }
});
