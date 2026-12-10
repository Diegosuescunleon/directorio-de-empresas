import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Directorio Oficial de Marcas, Empresas y Organizac 431b067681b78027a9bdcfbac03d2865.md"
OUTPUT = ROOT / "index.html"


def plain_markdown(text):
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = text.replace("\\*", "*").replace("\\!", "!").replace("\\&", "&")
    text = re.sub(r"[*_`]", "", text)
    return " ".join(text.strip().split())


def markdown_links(text):
    text = html.escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}" target="_blank" rel="noopener">{html.escape(m.group(1))}</a>',
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = text.replace("\\*", "*").replace("\\!", "!").replace("\\&", "&")
    return text


def clean_value(text):
    text = plain_markdown(text)
    text = re.sub(r"^[\s:*]+|[\s:*]+$", "", text)
    return text


def find_logo(section, heading):
    match = re.search(r"!\[[^\]]*\]\(([^)]+)\)", section)
    if match:
        candidate = ROOT / Path(match.group(1)).name
        if candidate.exists():
            return candidate.name
    names = re.findall(r"[\w-]+", heading.lower())
    for png in sorted(ROOT.glob("*.png")):
        normalized = png.stem.lower().replace("_", " ").replace("-", " ")
        if any(len(name) > 3 and name in normalized for name in names):
            return png.name
    return ""


markdown = SOURCE.read_text(encoding="utf-8")
lines = markdown.splitlines()
entities = []
sector = ""
current = []

for line in lines:
    sector_match = re.match(r"^## (.+)$", line)
    if sector_match and "Indice" not in sector_match.group(1):
        if current:
            pass
        sector = sector_match.group(1).strip()
        continue
    heading_match = re.match(r"^### (.+)$", line)
    if heading_match:
        if current:
            section = "\n".join(current)
            entities.append((current_heading, sector, section))
        current_heading = heading_match.group(1).strip()
        current = []
    elif current_heading if "current_heading" in locals() else False:
        current.append(line)

if current:
    entities.append((current_heading, sector, "\n".join(current)))

parsed = []
for name, entity_sector, section in entities:
    fields = {}
    for label in (
        "Lema Oficial",
        "Tipo de Entidad",
        "Sector",
        "Presencia Geografica",
        "Identificador Oficial (Handle)",
        "Que hacemos",
        "Nuestra Historia",
        "Canales Oficiales Verificados",
        "Redes previstas (pendientes de crear o confirmar)",
        "Contacto por WhatsApp (solo mensajes, no llamadas)",
    ):
        match = re.search(
            rf"^\s*(?:-\s*)?\*\*{re.escape(label)}:\*\*\s*(.+)$",
            section,
            flags=re.MULTILINE,
        )
        if match:
            fields[label] = match.group(1).strip()

    for field in ("Tipo de Entidad", "Presencia Geografica", "Identificador Oficial (Handle)",
                  "Que hacemos", "Nuestra Historia", "Lema Oficial"):
        if field in fields:
            fields[field] = clean_value(fields[field])

    logo = find_logo(section, name)
    parsed.append({
        "name": name,
        "sector": fields.get("Sector", entity_sector),
        "type": fields.get("Tipo de Entidad", ""),
        "location": fields.get("Presencia Geografica", ""),
        "handle": fields.get("Identificador Oficial (Handle)", ""),
        "tagline": fields.get("Lema Oficial", ""),
        "description": fields.get("Que hacemos", ""),
        "history": fields.get("Nuestra Historia", ""),
        "channels": fields.get("Canales Oficiales Verificados", ""),
        "pending": fields.get("Redes previstas (pendientes de crear o confirmar)", ""),
        "whatsapp": fields.get("Contacto por WhatsApp (solo mensajes, no llamadas)", ""),
        "logo": logo,
    })

sector_counts = {}
for entity in parsed:
    sector_counts[entity["sector"]] = sector_counts.get(entity["sector"], 0) + 1

data_json = json.dumps(parsed, ensure_ascii=False)

template = r"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#07111f">
  <meta name="description" content="Directorio oficial de marcas, empresas y organizaciones de Dragón Éburneo y Sheko Nekun.">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='12' fill='%2307111f'/%3E%3Ctext x='32' y='44' text-anchor='middle' font-family='Georgia' font-size='38' fill='%23c9a86a'%3EDE%3C/text%3E%3C/svg%3E">
  <title>Directorio Oficial | Dragón Éburneo / Sheko Nekun</title>
  <style>
    :root {
      --ink: #07111f;
      --navy: #0d1b2a;
      --cream: #f6f3ec;
      --paper: #fffdf8;
      --gold: #c9a86a;
      --gold-light: #ead8b3;
      --muted: #687386;
      --line: rgba(7, 17, 31, .11);
      --shadow: 0 18px 45px rgba(7, 17, 31, .10);
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      color: var(--ink);
      background:
        radial-gradient(circle at 85% 5%, rgba(201,168,106,.12), transparent 24rem),
        linear-gradient(180deg, #fbfaf6 0, var(--cream) 100%);
    }
    a { color: inherit; }
    .hero {
      min-height: 330px;
      display: grid;
      align-content: center;
      position: relative;
      overflow: hidden;
      color: white;
      background:
        linear-gradient(120deg, rgba(7,17,31,.96), rgba(13,27,42,.82)),
        url("ShekoNekun_negro_con_fondo_blanco.png") center/cover;
    }
    .hero::after {
      content: "";
      position: absolute;
      inset: 18px;
      border: 1px solid rgba(234,216,179,.28);
      pointer-events: none;
    }
    .hero-inner, .toolbar, main, .footer-inner {
      width: min(1180px, calc(100% - 40px));
      margin-inline: auto;
    }
    .hero-inner { position: relative; z-index: 1; padding: 64px 0; }
    .eyebrow {
      display: inline-flex;
      align-items: center;
      gap: 10px;
      margin-bottom: 14px;
      color: var(--gold-light);
      font-size: .74rem;
      font-weight: 800;
      letter-spacing: .18em;
      text-transform: uppercase;
    }
    .eyebrow::before { content: ""; width: 38px; height: 1px; background: var(--gold); }
    h1 {
      max-width: 800px;
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2.35rem, 7vw, 5.2rem);
      line-height: .96;
      letter-spacing: -.055em;
    }
    .hero p { max-width: 650px; margin: 20px 0 0; color: rgba(255,255,255,.76); line-height: 1.7; }
    .toolbar {
      position: relative;
      z-index: 3;
      display: grid;
      grid-template-columns: minmax(220px, 1fr) 210px 210px;
      gap: 10px;
      margin-top: -28px;
      padding: 12px;
      border: 1px solid rgba(255,255,255,.55);
      border-radius: 16px;
      background: rgba(255,253,248,.96);
      box-shadow: var(--shadow);
      backdrop-filter: blur(14px);
    }
    .control {
      min-height: 52px;
      width: 100%;
      border: 1px solid var(--line);
      border-radius: 10px;
      background: white;
      color: var(--ink);
      font: inherit;
      outline: none;
    }
    input.control { padding: 0 16px 0 44px; background: white url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%23687386' stroke-width='2'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-4-4'/%3E%3C/svg%3E") 15px center no-repeat; }
    select.control { padding: 0 38px 0 14px; cursor: pointer; }
    .control:focus { border-color: var(--gold); box-shadow: 0 0 0 3px rgba(201,168,106,.15); }
    main { padding: 42px 0 72px; }
    .stats {
      display: flex;
      justify-content: space-between;
      align-items: end;
      margin-bottom: 22px;
    }
    .stats h2 { margin: 0; font-family: Georgia, "Times New Roman", serif; font-size: 1.9rem; }
    #count { color: var(--muted); font-size: .88rem; }
    .grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 18px;
    }
    .card {
      display: flex;
      min-height: 330px;
      flex-direction: column;
      overflow: hidden;
      border: 1px solid var(--line);
      border-radius: 16px;
      background: var(--paper);
      box-shadow: 0 8px 25px rgba(7,17,31,.045);
      transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease;
      cursor: pointer;
    }
    .card:hover { transform: translateY(-5px); border-color: rgba(201,168,106,.75); box-shadow: 0 20px 40px rgba(7,17,31,.11); }
    .card-media {
      height: 178px;
      display: grid;
      place-items: center;
      border-bottom: 1px solid var(--line);
      background:
        linear-gradient(135deg, rgba(201,168,106,.10), transparent),
        #f4f1e8;
    }
    .card-media img { max-width: 72%; max-height: 138px; object-fit: contain; }
    .card-media .fallback {
      display: grid;
      width: 82px;
      height: 82px;
      place-items: center;
      border: 1px solid rgba(201,168,106,.55);
      border-radius: 50%;
      color: var(--gold);
      font-family: Georgia, serif;
      font-size: 1.8rem;
    }
    .card-body { display: flex; flex: 1; flex-direction: column; padding: 18px 20px 16px; }
    .sector { color: #9a7b43; font-size: .68rem; font-weight: 850; letter-spacing: .12em; text-transform: uppercase; }
    .card h3 { margin: 7px 0 7px; font-family: Georgia, "Times New Roman", serif; font-size: 1.35rem; line-height: 1.1; }
    .tagline { min-height: 42px; margin: 0; color: var(--muted); font-size: .86rem; line-height: 1.5; }
    .card-foot {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: auto;
      padding-top: 14px;
      color: var(--muted);
      font-size: .75rem;
    }
    .card-foot strong { color: var(--ink); }
    .arrow { width: 30px; height: 30px; display: grid; place-items: center; border: 1px solid var(--line); border-radius: 50%; }
    .empty { grid-column: 1/-1; padding: 70px 20px; text-align: center; color: var(--muted); }
    footer { border-top: 1px solid var(--line); background: #ebe6da; }
    .footer-inner { display: flex; justify-content: space-between; gap: 20px; padding: 26px 0; color: var(--muted); font-size: .78rem; }
    dialog {
      width: min(760px, calc(100% - 30px));
      max-height: calc(100vh - 30px);
      border: 0;
      border-radius: 18px;
      padding: 0;
      color: var(--ink);
      background: var(--paper);
      box-shadow: 0 30px 100px rgba(7,17,31,.34);
    }
    dialog::backdrop { background: rgba(7,17,31,.74); backdrop-filter: blur(5px); }
    .modal-head {
      display: grid;
      grid-template-columns: 120px 1fr 38px;
      gap: 18px;
      align-items: center;
      padding: 22px;
      border-bottom: 1px solid var(--line);
      background: #f7f4eb;
    }
    .modal-logo { height: 92px; display: grid; place-items: center; }
    .modal-logo img { max-width: 100%; max-height: 92px; object-fit: contain; }
    .modal-head h2 { margin: 5px 0 6px; font-family: Georgia, serif; font-size: clamp(1.5rem, 5vw, 2.25rem); }
    .modal-head p { margin: 0; color: var(--muted); }
    .close { width: 38px; height: 38px; border: 1px solid var(--line); border-radius: 50%; background: white; cursor: pointer; font-size: 1.2rem; }
    .modal-body { max-height: calc(100vh - 180px); overflow-y: auto; padding: 24px 28px 30px; }
    .modal-body h3 { margin: 24px 0 7px; color: #927241; font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; }
    .modal-body h3:first-child { margin-top: 0; }
    .modal-body p { margin: 0; color: #374151; line-height: 1.75; }
    .modal-meta { display: grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap: 10px; }
    .meta-box { padding: 12px 14px; border: 1px solid var(--line); border-radius: 10px; background: #faf8f2; }
    .meta-box span { display: block; color: var(--muted); font-size: .68rem; text-transform: uppercase; }
    .meta-box strong { display: block; margin-top: 4px; font-size: .88rem; }
    .modal-body a { color: #8a682d; text-decoration-thickness: 1px; text-underline-offset: 3px; }
    @media (max-width: 900px) {
      .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .toolbar { grid-template-columns: 1fr 1fr; }
      .toolbar input { grid-column: 1/-1; }
    }
    @media (max-width: 620px) {
      .hero-inner, .toolbar, main, .footer-inner { width: min(100% - 24px, 1180px); }
      .hero { min-height: 290px; }
      .hero-inner { padding: 48px 0 60px; }
      .toolbar { grid-template-columns: 1fr; }
      .toolbar input { grid-column: auto; }
      .grid { grid-template-columns: 1fr; }
      .stats { align-items: start; flex-direction: column; gap: 5px; }
      .footer-inner { flex-direction: column; }
      .modal-head { grid-template-columns: 72px 1fr 38px; gap: 10px; padding: 14px; }
      .modal-logo { height: 72px; }
      .modal-logo img { max-height: 72px; }
      .modal-body { padding: 20px; }
      .modal-meta { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header class="hero">
    <div class="hero-inner">
      <span class="eyebrow">Nodo central de identidad</span>
      <h1>Directorio<br>Oficial</h1>
      <p>Marcas, empresas y organizaciones de Dragón Éburneo y Sheko Nekun. Información institucional, trayectoria y canales oficiales verificados.</p>
    </div>
  </header>

  <div class="toolbar" aria-label="Controles del directorio">
    <input id="search" class="control" type="search" placeholder="Buscar entidad, sector o ubicación…" autocomplete="off">
    <select id="sector" class="control" aria-label="Filtrar por sector">
      <option value="">Todos los sectores</option>
    </select>
    <select id="sort" class="control" aria-label="Ordenar entidades">
      <option value="name">Orden alfabético</option>
      <option value="sector">Por sector</option>
    </select>
  </div>

  <main>
    <div class="stats">
      <h2>Entidades oficiales</h2>
      <span id="count"></span>
    </div>
    <section id="grid" class="grid" aria-live="polite"></section>
  </main>

  <footer>
    <div class="footer-inner">
      <span>Dragón Éburneo / Sheko Nekun</span>
      <span>Directorio institucional verificado</span>
    </div>
  </footer>

  <dialog id="modal">
    <div class="modal-head">
      <div class="modal-logo" id="modalLogo"></div>
      <div>
        <span class="sector" id="modalSector"></span>
        <h2 id="modalName"></h2>
        <p id="modalHandle"></p>
      </div>
      <button class="close" id="closeModal" aria-label="Cerrar">×</button>
    </div>
    <div class="modal-body" id="modalBody"></div>
  </dialog>

  <script>
    const entities = __DATA__;
    const grid = document.getElementById("grid");
    const search = document.getElementById("search");
    const sectorSelect = document.getElementById("sector");
    const sortSelect = document.getElementById("sort");
    const count = document.getElementById("count");
    const modal = document.getElementById("modal");
    const sectors = [...new Set(entities.map(e => e.sector).filter(Boolean))].sort((a,b) => a.localeCompare(b));

    sectors.forEach(sector => {
      const option = document.createElement("option");
      option.value = sector;
      option.textContent = sector;
      sectorSelect.appendChild(option);
    });

    function escapeHtml(value) {
      return String(value || "").replace(/[&<>"']/g, char => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#039;" })[char]);
    }

    function inlineLinks(value) {
      let result = escapeHtml(value);
      return result.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    }

    function logoMarkup(entity, className = "") {
      if (!entity.logo) return '<span class="fallback">DE</span>';
      return `<img class="${className}" src="${encodeURI(entity.logo)}" alt="Logo oficial de ${escapeHtml(entity.name)}" loading="lazy">`;
    }

    function render() {
      const term = search.value.trim().toLowerCase();
      const sector = sectorSelect.value;
      let filtered = entities.filter(entity => {
        const matchesSector = !sector || entity.sector === sector;
        const haystack = [entity.name, entity.sector, entity.location, entity.description, entity.handle, entity.tagline].join(" ").toLowerCase();
        return matchesSector && (!term || haystack.includes(term));
      });
      filtered.sort((a,b) => sortSelect.value === "sector"
        ? a.sector.localeCompare(b.sector) || a.name.localeCompare(b.name)
        : a.name.localeCompare(b.name));

      count.textContent = `${filtered.length} de ${entities.length} entidades`;
      if (!filtered.length) {
        grid.innerHTML = '<div class="empty"><strong>No se encontraron entidades.</strong><br>Prueba con otro término o sector.</div>';
        return;
      }
      grid.innerHTML = filtered.map((entity, index) => `
        <article class="card" tabindex="0" data-index="${entities.indexOf(entity)}" aria-label="Ver información de ${escapeHtml(entity.name)}">
          <div class="card-media">${logoMarkup(entity)}</div>
          <div class="card-body">
            <span class="sector">${escapeHtml(entity.sector)}</span>
            <h3>${escapeHtml(entity.name)}</h3>
            <p class="tagline">${escapeHtml(entity.tagline || entity.description || "")}</p>
            <div class="card-foot">
              <span><strong>${escapeHtml(entity.location || "Alcance internacional")}</strong></span>
              <span class="arrow" aria-hidden="true">→</span>
            </div>
          </div>
        </article>
      `).join("");
    }

    function openEntity(entity) {
      document.getElementById("modalLogo").innerHTML = logoMarkup(entity);
      document.getElementById("modalSector").textContent = entity.sector || "";
      document.getElementById("modalName").textContent = entity.name;
      document.getElementById("modalHandle").textContent = entity.handle || "";

      const meta = `
        <div class="modal-meta">
          ${entity.type ? `<div class="meta-box"><span>Tipo de entidad</span><strong>${escapeHtml(entity.type)}</strong></div>` : ""}
          ${entity.location ? `<div class="meta-box"><span>Presencia</span><strong>${escapeHtml(entity.location)}</strong></div>` : ""}
        </div>`;
      const sections = [
        ["Lema oficial", entity.tagline],
        ["Qué hacemos", entity.description],
        ["Nuestra historia", entity.history],
        ["Canales oficiales verificados", entity.channels],
        ["Redes previstas", entity.pending],
        ["Contacto por WhatsApp", entity.whatsapp],
      ].filter(([, value]) => value);

      document.getElementById("modalBody").innerHTML = meta + sections.map(([title, value]) =>
        `<h3>${title}</h3><p>${inlineLinks(value)}</p>`
      ).join("");
      modal.showModal();
    }

    grid.addEventListener("click", event => {
      const card = event.target.closest(".card");
      if (card) openEntity(entities[Number(card.dataset.index)]);
    });
    grid.addEventListener("keydown", event => {
      if ((event.key === "Enter" || event.key === " ") && event.target.closest(".card")) {
        event.preventDefault();
        openEntity(entities[Number(event.target.closest(".card").dataset.index)]);
      }
    });
    document.getElementById("closeModal").addEventListener("click", () => modal.close());
    modal.addEventListener("click", event => {
      if (event.target === modal) modal.close();
    });
    search.addEventListener("input", render);
    sectorSelect.addEventListener("change", render);
    sortSelect.addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""

OUTPUT.write_text(template.replace("__DATA__", data_json), encoding="utf-8")
print(f"Built {OUTPUT.name}: {len(parsed)} entities across {len(sector_counts)} sectors")
