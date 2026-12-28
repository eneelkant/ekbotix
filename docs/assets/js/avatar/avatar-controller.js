/**
 * Speech synthesis, dialogue prompts, and lip-sync driver for EkbotixAvatarScene.
 */
(function (global) {
  'use strict';

  const DIALOGUE = {
    welcome: {
      label: 'Welcome',
      text: "Hi, I'm Neelkant. Welcome to Ekbotix.",
    },
    who: {
      label: 'Who am I?',
      text: "I'm Neelkant — a technology and marketing automation specialist. I build intelligent workflows, AI-powered tools, CRM integrations, and developer systems under the Ekbotix brand.",
    },
    build: {
      label: 'What do I build?',
      text: 'I build marketing automation architectures, CRM and MarTech integrations, analytics plumbing, MCP-based AI agents, and open-source developer tools you can explore in the GitHub Store.',
    },
    ai: {
      label: 'My AI projects',
      text: 'My AI work focuses on MCP servers and agent tooling — including Salesforce account management MCP, email validation as an MCP tool, ads plugins, and research into human-in-the-loop agent workflows.',
    },
    marketing: {
      label: 'Marketing automation',
      text: 'My marketing automation experience spans HubSpot, Salesforce, lifecycle orchestration, lead qualification, sync design, and closed-loop reporting with GA4 and GTM — always with honest data definitions.',
    },
    github: {
      label: 'My GitHub projects',
      text: 'Browse the Ekbotix Store for my public repositories — from email validation and SEO automation to MCP integrations and the Ekbotix portfolio itself. Stars and dates come from GitHub metadata, not invented metrics.',
    },
  };

  class AvatarController {
    constructor(mount, sceneApi) {
      this.mount = mount;
      this.scene = sceneApi;
      this.utterance = null;
      this.speaking = false;
      this._mouthTimer = null;
      this.panel = mount.closest('[data-avatar-panel]') || mount.parentElement;
      this._bindUi();
    }

    _bindUi() {
      const root = this.panel;
      this.caption = root.querySelector('[data-avatar-caption]');
      this.status = root.querySelector('[data-avatar-status]');
      this.btnTalk = root.querySelector('[data-avatar-talk]');
      this.btnStop = root.querySelector('[data-avatar-stop]');
      this.prompts = root.querySelector('[data-avatar-prompts]');

      if (this.prompts) {
        this.prompts.innerHTML = Object.entries(DIALOGUE)
          .filter(([k]) => k !== 'welcome')
          .map(
            ([key, item]) =>
              `<button type="button" class="avatar-prompt" data-prompt="${key}">${item.label}</button>`
          )
          .join('');
        this.prompts.addEventListener('click', (e) => {
          const btn = e.target.closest('[data-prompt]');
          if (!btn) return;
          this.speakKey(btn.getAttribute('data-prompt'));
        });
      }

      this.btnTalk?.addEventListener('click', () => this.speakKey('welcome'));
      this.btnStop?.addEventListener('click', () => this.stop());
      if (this.caption) this.caption.textContent = DIALOGUE.welcome.text;
    }

    _setStatus(text) {
      if (this.status) this.status.textContent = text;
    }

    _supportsSpeech() {
      return typeof window !== 'undefined' && 'speechSynthesis' in window && 'SpeechSynthesisUtterance' in window;
    }

    speakKey(key) {
      const item = DIALOGUE[key] || DIALOGUE.welcome;
      this.speak(item.text);
    }

    speak(text) {
      this.stop();
      if (this.caption) this.caption.textContent = text;

      if (!this._supportsSpeech()) {
        this._setStatus('Speech synthesis unavailable — showing text only.');
        this._simulateMouth(Math.min(6000, text.length * 45));
        return;
      }

      const u = new SpeechSynthesisUtterance(text);
      u.rate = 1;
      u.pitch = 1;
      u.lang = 'en-IN';
      this.utterance = u;
      this.speaking = true;
      this.scene?.setSpeaking(true);
      this.mount.classList.add('is-speaking');
      this._setStatus('Speaking…');
      this.btnStop?.removeAttribute('hidden');
      this.btnTalk?.setAttribute('aria-pressed', 'true');

      // Approximate lip-sync while utterance runs
      this._mouthTimer = setInterval(() => {
        if (!this.speaking) return;
        const amp = 0.2 + Math.random() * 0.8;
        this.scene?.setMouth(amp);
        this.scene?.setSmile(0.2 + Math.random() * 0.3);
      }, 80);

      const minMs = Math.min(8000, Math.max(1800, text.length * 40));
      const started = Date.now();
      const finish = () => {
        const elapsed = Date.now() - started;
        if (elapsed < minMs && this.speaking) {
          // Keep lip-sync alive briefly when the host has no voices / instant end.
          setTimeout(() => this._onEnd(), minMs - elapsed);
          return;
        }
        this._onEnd();
      };
      u.onend = finish;
      u.onerror = finish;
      window.speechSynthesis.cancel();
      try {
        window.speechSynthesis.speak(u);
        // Some environments fire end immediately with zero voices.
        setTimeout(() => {
          if (this.speaking && !window.speechSynthesis.speaking) {
            this._setStatus('Speaking… (text mode)');
          }
        }, 120);
      } catch (_) {
        this._simulateMouth(minMs);
      }
    }

    _simulateMouth(ms) {
      this.speaking = true;
      this.scene?.setSpeaking(true);
      this.mount.classList.add('is-speaking');
      this.btnStop?.removeAttribute('hidden');
      const start = Date.now();
      this._mouthTimer = setInterval(() => {
        if (Date.now() - start > ms) {
          this._onEnd();
          return;
        }
        this.scene?.setMouth(0.2 + Math.random() * 0.8);
      }, 80);
    }

    _onEnd() {
      this.speaking = false;
      this.scene?.setSpeaking(false);
      this.scene?.setMouth(0);
      this.scene?.setSmile(0);
      this.mount.classList.remove('is-speaking');
      this._setStatus('Idle');
      this.btnStop?.setAttribute('hidden', '');
      this.btnTalk?.setAttribute('aria-pressed', 'false');
      if (this._mouthTimer) {
        clearInterval(this._mouthTimer);
        this._mouthTimer = null;
      }
      this.utterance = null;
    }

    stop() {
      if (this._supportsSpeech()) window.speechSynthesis.cancel();
      this._onEnd();
      this._setStatus('Stopped');
    }
  }

  async function bootAvatar() {
    const mount = document.getElementById('avatar-mount');
    if (!mount) return null;
    const Scene = global.EkbotixAvatarScene;
    if (!Scene) {
      console.warn('[avatar] scene module missing');
      return null;
    }
    // Lazy: wait until near viewport
    const start = async () => {
      if (mount.dataset.booted) return;
      mount.dataset.booted = '1';
      const scene = new Scene(mount);
      const api = await scene.init();
      const controller = new AvatarController(mount, api);
      mount._avatar = { scene, api, controller };
      return mount._avatar;
    };

    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver((entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          io.disconnect();
          start();
        }
      }, { rootMargin: '120px' });
      io.observe(mount);
    } else {
      await start();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootAvatar);
  } else {
    bootAvatar();
  }

  global.EkbotixAvatarController = AvatarController;
  global.EkbotixAvatarDialogue = DIALOGUE;
})(window);
