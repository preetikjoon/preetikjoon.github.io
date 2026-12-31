---
title: Case Studies
hide:
  - navigation
  - toc
---

<style>
.work h1 { margin:0 0 .3rem; }
.md-typeset a.row { display:grid; grid-template-columns:6.5rem 1fr; margin:1.1rem 0; border-radius:.9rem; overflow:hidden; border:1px solid var(--md-default-fg-color--lightest); color:var(--md-default-fg-color); transition:box-shadow .2s,transform .2s; }
.md-typeset a.row:hover, .md-typeset a.row:focus-visible { transform:translateX(5px); box-shadow:0 .8rem 1.6rem -.7rem var(--c); }
.row .num { display:flex; align-items:center; justify-content:center; background:var(--c); color:#fff; font-size:2.2rem; font-weight:800; }
.row .info { display:block; padding:1.1rem 1.3rem; }
.row .name { display:block; font-size:1.15rem; font-weight:800; }
.row .problem { display:block; margin:.35rem 0; }
.row .who { display:block; font-size:.68rem; font-weight:700; }
.row .tags { display:flex; flex-wrap:wrap; gap:.35rem; margin:.6rem 0 0; }
.row .tags span { border:1.5px solid var(--c); border-radius:999px; padding:.05rem .6rem; font-size:.62rem; }
@media (max-width:600px) { .md-typeset a.row { grid-template-columns:1fr; } .row .num { padding:.4rem; font-size:1.4rem; } }
</style>

<div class="work" markdown="0">
  <h1>Case studies</h1>
  <p>Three problems, and how I approached each one. Pick a project for the requirements, architecture and trade-offs.</p>
  <a class="row" style="--c:#6d28d9" href="erp-lakehouse-migration/">
    <span class="num">01</span>
    <span class="info">
      <span class="name">ERP to Databricks Lakehouse →</span>
      <span class="problem">Finance reporting was stuck in tightly coupled ERP views and PL/SQL packages, with slow batch runs.</span>
      <span class="who">My role: Technical Product Owner &amp; Lead Data Architect</span>
      <span class="tags"><span>Databricks SQL</span><span>PySpark</span><span>Unity Catalog</span><span>Lakeflow</span><span>CDC</span></span>
    </span>
  </a>
  <a class="row" style="--c:#db2777" href="financial-data-product/">
    <span class="num">02</span>
    <span class="info">
      <span class="name">Financial Analytics Data Product →</span>
      <span class="problem">FP&amp;A relied on Excel extracts and copied regional views, so each new metric took weeks.</span>
      <span class="who">My role: Technical Product Owner &amp; Data Governance Lead</span>
      <span class="tags"><span>Unity Catalog</span><span>Delta Lake</span><span>Databricks SQL</span><span>AI/BI Dashboards</span></span>
    </span>
  </a>
  <a class="row" style="--c:#0d9488" href="enterprise-rag-assistant/">
    <span class="num">03</span>
    <span class="info">
      <span class="name">Enterprise Knowledge Assistant →</span>
      <span class="problem">Teams searched thousands of scattered documents, and generic chat tools made up answers.</span>
      <span class="who">My role: Technical AI Product Owner &amp; Solutions Architect</span>
      <span class="tags"><span>Vector Search</span><span>Python</span><span>MLflow</span><span>Foundation Model APIs</span></span>
    </span>
  </a>
</div>
