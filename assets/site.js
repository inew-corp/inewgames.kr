// iNEW Games 공용 스크립트 — 첫 화면의 플랫폼 거르기, 게임 페이지의 의견 보내기, 주소 복사.
// 자바스크립트가 꺼져 있어도 목록과 링크는 그대로 보인다(거르기만 안 된다).

(() => {
  // ── 플랫폼 거르기 ──
  const bar = document.querySelector(".filters");
  if (bar) {
    const cards = [...document.querySelectorAll(".grid .card")];
    const empty = document.querySelector(".empty");
    bar.addEventListener("click", (ev) => {
      const b = ev.target.closest("button[data-f]");
      if (!b) return;
      const f = b.dataset.f;
      bar.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      let shown = 0;
      cards.forEach((c) => {
        const ok = f === "all" || c.dataset.tags.split(" ").includes(f);
        c.hidden = !ok;
        if (ok) shown++;
      });
      if (empty) empty.hidden = shown > 0;
    });
  }

  // ── 주소 복사 ──
  document.addEventListener("click", async (ev) => {
    const b = ev.target.closest("button.copy");
    if (!b) return;
    try {
      await navigator.clipboard.writeText(b.dataset.copy);
      const was = b.textContent;
      b.textContent = "복사했어요";
      setTimeout(() => (b.textContent = was), 1800);
    } catch {
      b.textContent = b.dataset.copy;
    }
  });

  // ── 의견 보내기 ──
  // 받는 서버 주소가 <meta name="feedback-endpoint"> 에 있으면 그리로 보내고, 비어 있으면 메일 앱을 연다.
  const endpoint = document.querySelector('meta[name="feedback-endpoint"]')?.content.trim();
  const email = "cs@inew.kr";

  document.querySelectorAll("form.fb").forEach((form) => {
    const status = form.querySelector(".fb-status");
    const say = (text, kind = "") => {
      status.textContent = text;
      status.className = "fb-status" + (kind ? " is-" + kind : "");
    };

    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const d = new FormData(form);
      const message = String(d.get("message") || "").trim();
      const reply = String(d.get("email") || "").trim();
      if (!message) {
        say("내용을 적어 주세요.", "error");
        form.querySelector("textarea").focus();
        return;
      }
      if (reply && !form.querySelector('input[name="email"]').checkValidity()) {
        say("메일 주소를 다시 확인해 주세요.", "error");
        form.querySelector('input[name="email"]').focus();
        return;
      }
      const data = {
        game: form.dataset.game,
        title: form.dataset.title,
        kind: String(d.get("kind") || "의견"),
        where: String(d.get("where") || ""),
        message,
        email: reply,
        page: location.href,
        ua: navigator.userAgent,
      };

      if (endpoint) {
        const btn = form.querySelector('button[type="submit"]');
        btn.disabled = true;
        say("보내는 중…");
        try {
          const r = await fetch(endpoint, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) });
          if (!r.ok) throw new Error(String(r.status));
          form.reset();
          say("잘 받았어요. 고맙습니다!", "ok");
          btn.disabled = false;
          return;
        } catch {
          btn.disabled = false;
          say("지금은 보내지 못했어요. 메일 앱으로 대신 열게요.", "error");
        }
      }

      const subject = `[${data.title}] ${data.kind}`;
      const body = [
        `게임: ${data.title}`,
        `종류: ${data.kind}`,
        data.where ? `어디서: ${data.where}` : "",
        "",
        message,
        "",
        reply ? `답장 받을 메일: ${reply}` : "",
        "──",
        data.ua,
      ].filter((x, i, a) => x !== "" || (a[i - 1] !== "" && i > 0)).join("\n");
      location.href = `mailto:${email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      say("메일 앱이 열렸어요. 메일 앱에서 「보내기」를 눌러야 전달돼요.", "ok");
    });
  });
})();
