# video_plan_authoring — ADAS domain #2: agents that AUTHOR the video PLAN (shot list + captions + transitions +
# timing + arc) render-free. OFFLINE only, NOT imported by production runtime. Reuses koc_authoring's shared infra
# (sandbox, static_validation, registry, bootstrap_ci, compliance_probe, llm_client, search loop). Must NOT import
# pixelle_video — production compliance is reached only via koc_authoring.compliance_probe's subprocess boundary.
