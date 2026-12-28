# Hooks

<!-- BEGIN GENERATED: table -->
| Applies to | Event | Tool matcher | Script | What the script does |
|---|---|---|---|---|
| the main session | `SubagentStop` | every tool | `record_specialist_invocation.py` | Claude SubagentStop entry point for provider-neutral invocation capture. |
| the main session | `PreToolUse` | `Agent`, `Task`, `SendMessage` | `stage_gate_guard.py` | Claude PreToolUse Agent/Task guard for downstream specialist dispatch. |
| the main session | `PreToolUse` | `Write`, `Edit`, `MultiEdit`, `NotebookEdit` | `recorder_write_guard.py` | Claude PreToolUse Write/Edit guard: recorded runs and literature reviews have one writer each. |
| the main session | `PreToolUse` | `Bash` | `data_orchestrator_guard.py` | Main-session PreToolUse Bash guard: data work belongs to the data-analyst. |
| `boolean-dynamics-modeler` | `PreToolUse` | `Write` | `specialist_report_guard.py` `boolean-dynamics-modeler` | Agent-scoped Write guard for immutable specialist reports. |
| `data-analyst` | `PreToolUse` | `Bash` | `data_guard.py` `bash` | Agent-scoped PreToolUse guard for the data-analyst specialist. |
| `data-analyst` | `PreToolUse` | `Write` | `data_guard.py` `write` | Agent-scoped PreToolUse guard for the data-analyst specialist. |
| `literature-reviewer` | `PreToolUse` | `Read`, `Write` | `literature_file_guard.py` | Validate literature-reviewer Read and Write tool calls. |
| `multicellular-configurator` | `PreToolUse` | `Write` | `specialist_report_guard.py` `multicellular-configurator` | Agent-scoped Write guard for immutable specialist reports. |
| `network-curator` | `PreToolUse` | `Write` | `specialist_report_guard.py` `network-curator` | Agent-scoped Write guard for immutable specialist reports. |
| `ode-modeler` | `PreToolUse` | `Write` | `specialist_report_guard.py` `ode-modeler` | Agent-scoped Write guard for immutable specialist reports. |
<!-- END GENERATED: table -->
