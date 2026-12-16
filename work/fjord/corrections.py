from pathlib import Path
p=Path('../../outputs/OrcaLab')
for d in ('array','tracks','overlap'):
 f=p/d/'index.html';s=f.read_text()
 if 'Species correction' not in s:
  s=s.replace('</h1>','</h1><p><strong>Species correction</strong> · WhaleSonic field notes identify humpbacks alongside orcas on December 12 (recording 31) and December 29 (65). Treat sounds from these excerpts as mixed species. <a href="../fjord/index.html">Updated tracking and audit ↗</a></p>',1);f.write_text(s)
for f in [p/'tracks/notes.md',p/'array/methods.md',p/'overlap/report.md']:
 s=f.read_text().replace('Selected session summaries did not mention humpbacks. Known mixtures were set aside.','The acoustic summaries missed mixed-species information in other fields. The original analysis included known mixtures.')
 if 'Species correction' not in s:
  a,b=s.split('\n',1);f.write_text(a+'\n\n**Species correction.** Field notes for recordings 31 and 65 explicitly mention humpbacks with orcas. The prior exclusion of known mixtures was incomplete. Treat the December 29 exchange as unassigned. Original analyses below are preserved for audit. See [updated analysis](../fjord/index.html).\n'+b)
