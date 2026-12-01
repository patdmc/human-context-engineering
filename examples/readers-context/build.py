"""The Reader's Context: figures and sources as data, rendered to one page. Built into docs/ by tools/build_site.py."""
from html import escape as e
LOCH=200
base=.178; G=[("Unaided",0,1),("Summary, straight away",.030,0),("Practice test",.169,1),("Explain it to yourself",.179,1),("Summary, after a delay",.210,1)]
def hb(rows,mx,w=470,lab=166,h=30):
    o='<svg viewBox="0 0 %d %d" role="img" aria-label="%s">'%(w,len(rows)*h+4,e("; ".join("%s %s"%(a,c) for a,b,c,k in rows)))
    for i,(a,b,c,k) in enumerate(rows):
        y=i*h; bw=b/mx*(w-lab-84)
        o+='<text x="0" y="%d">%s</text><rect class="%s" x="%d" y="%d" width="%.1f" height="18"/><text class="v" x="%.1f" y="%d">%s</text>'%(y+17,e(a),k,lab,y+4,bw,lab+bw+8,y+18,e(c))
    return o+"</svg>"
def mins(l): m=round(l*60/LOCH); return "%d min"%m if m<120 else "%d h %d min"%(m//60,m%60)
cost=hb([("Google's median, 24 lines",24,mins(24),"b2"),("Lucent's median, 263",263,mins(263),"b2"),("One agent commit, 970",970,mins(970),"b1")],970,w=470,lab=190)
know=hb([(a,base+g,"%.2f"%(base+g)+("" if s else " no detectable gain"),"b1" if i==0 else "b2" if s else "b0") for i,(a,g,s) in enumerate(G)],1.0)
size=hb([("Small change",59,"59%","b2"),("Large change",35,"35%","b1")],100)
pos=hb([(a,100*k/n,"%d%% (%d of %d)"%(round(100*k/n),k,n),c) for a,k,n,c in (("Defect A, first file",34,56,"b2"),("Defect A, last file",18,50,"b1"),("Defect B, first file",26,50,"b0"),("Defect B, last file",24,56,"b0"))],100)
# practice: machine, person, evidence kind, what is known
P=[
("Token budget","Say what there is to read before asking for it, and keep one change small","t","Reviewers found more of the seeded defects in the small change."),
("What matters goes where it is not lost","Put the part that decides first, not in file order","t","For one defect, 61% found it in the first file and 36% in the last. For the other, no detectable difference. Writing the order in the description is another matter: pull requests that did merged less often, perhaps because they were harder."),
("Progressive disclosure","Open in place, at the reader's pace, with one sentence on each closed part saying what is at stake","e","Titles alone were skipped often. With a one-sentence preview, fewer were. Neither detectably raised comprehension (48 readers, a privacy policy)."),
("Forced into context","A script puts open obligations, irreversible steps and unmet intent on the page, whatever the reader opens","m","Reasoning: it does not rely on anyone knowing to ask."),
("Evals","Before approving, say what the change does and what could break, from memory, after a gap","e","A delayed summary more than doubled how well people judged their own understanding. Reading questions with their answers did nothing detectable."),
("Compaction","State where things stand. Keep the source one step away","a","Against: model summaries made broader claims than the paper far more often than people's did. Learning from a synthesis went less deep than from a search."),
("Fresh context per task","One class of change per review","t","Mixed: 28 people reviewing a mixed change or the same change split. Split, fewer false alarms; no detectable gain in defects found, or in time."),
("A second model reads it","Use it, and do not count it as a person's reading","a","Against: given an LLM's review, 29 professionals found no more of the serious issues and saved no time."),
]
KIND={"t":("tested in code review","●"),"e":("tested elsewhere: reading, learning","◐"),"m":("reasoning only","○"),"a":("evidence against it as usually done","✕")}
prow="".join('<tr class="k%s"><td>%s</td><td><b>%s</b></td><td class="mk" title="%s">%s</td><td class="wh">%s</td></tr>'%(k,e(a),e(b),KIND[k][0],KIND[k][1],e(c)) for a,b,k,c in P)
SRC=[
(1,"Kemerer and Paulk 2009, IEEE TSE 35(4)","https://doi.org/10.1109/TSE.2009.27","200 lines an hour or less was an effective review rate. Abstract only; people reviewing their own work in a training course"),
(1,"Commit d7c5cd5, this project","https://github.com/patdmc/human-context-engineering/commit/d7c5cd5","970 lines added, tests and styles included; the 221 removed are not counted"),
(1,"Sadowski et al. 2018, ICSE-SEIP (Google)","https://doi.org/10.1145/3183519.3183525","Median change 24 lines, and 263 at Lucent as it cites from Rigby and Bird. What they do, not what is best"),
(1,"Cowan 2010, Current Directions","https://pmc.ncbi.nlm.nih.gov/articles/PMC2864034/","3 to 5 meaningful items in young adults. Expertise changes what counts as one item"),
(0,"Baum, Schneider and Bacchelli 2019, EMSE","https://doi.org/10.1007/s10664-018-9676-8","59% and 35% of seeded defects, 50 people. The small change always came first, so order is mixed in"),
(1,"Fregnan et al. 2022, ESEC/FSE","https://arxiv.org/abs/2208.04259","34 of 56 against 18 of 50 for one defect; no detectable difference for the other. 106 people, one change; the paper reports 64% lower odds"),
(1,"di Biase et al. 2019, PeerJ Computer Science","https://pmc.ncbi.nlm.nih.gov/articles/PMC7924728/","28 people; fewer false positives when split (p = 0.03), no significant difference in defects found"),
(1,"Pull request descriptions, 2026 preprint","https://arxiv.org/abs/2602.14611","Odds ratio 0.351 for merging when a review order is given; 156 projects; not a measure of understanding"),
(1,"Yang et al., metacomprehension meta-analysis","https://discovery.ucl.ac.uk/10150804/","115 studies, 15,889 people: 0.178 unaided, gains as drawn. Student texts, not code. Another meta-analysis found no gain from self-explaining"),
(1,"Collapsible privacy policy study, 2026 preprint","https://arxiv.org/abs/2603.13747","48 people, eye tracking"),
(1,"Tufano et al. 2024 preprint","https://arxiv.org/abs/2411.11401","29 professionals, 72 reviews"),
(1,"Peters and Chin-Yee 2025, Royal Society Open Science","https://doi.org/10.1098/rsos.241776","Odds ratio 4.85 for broader claims than in human-written summaries; science papers"),
(1,"Melumad and Yun 2025, PNAS Nexus","https://doi.org/10.1093/pnasnexus/pgaf316","Abstract only"),
(1,"Xia et al. 2018, IEEE TSE","https://doi.org/10.1109/TSE.2017.2734091","About 58% of time on understanding programs. Abstract only; before AI coding"),
(1,"Liu et al. 2023, Lost in the Middle","https://arxiv.org/abs/2307.03172","A model lost more than 20% when the answer sat in the middle. An old model"),
]
srows="".join('<li><span class="mk">%s</span> <a href="%s">%s</a>. %s</li>'%("●" if k else "○",u,e(a),e(b)) for k,a,u,b in SRC)
T='''<title>The Reader's Context</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Jost:wght@400;500;600&display=swap">
<style>
/* Layout: four measured drops side by side, then one grid for what to show whom, then the practices with their evidence. */
:root{--bg:#fff;--fg:#151b33;--muted:#5a6072;--rule:#d6d9e2;--hi:#f1f2f6;--sig:#c8321b;--f0:#7fb5ec;--f1:#eeaa55;--f2:#5fbfa9;--none:#d3d7e0;--disp:Jost,system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#10182b;--fg:#e4e9f5;--muted:#a3adc3;--rule:#2c3850;--hi:#1a2540;--sig:#ff8165;--f0:#6ba6e4;--f1:#e0a14e;--f2:#58bda6;--none:#47536d;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#10182b;--fg:#e4e9f5;--muted:#a3adc3;--rule:#2c3850;--hi:#1a2540;--sig:#ff8165;--f0:#6ba6e4;--f1:#e0a14e;--f2:#58bda6;--none:#47536d;color-scheme:dark}
*{box-sizing:border-box}body{background:var(--bg);color:var(--fg);font:16px/1.42 var(--disp);padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:24px 56px}
.sheet{max-width:1140px;margin:0 auto}.ey{font:12px/1.5 var(--mono);color:var(--muted);margin:0 0 10px}.ey b,.open{color:var(--sig);font-weight:500}a{color:inherit}
h1{font-size:clamp(26px,3.8vw,43px);line-height:1.13;font-weight:500;margin:0 0 10px;max-width:22em;text-wrap:balance}.lead{font-size:clamp(19px,2.2vw,25px);margin:0 0 8px;max-width:44em}.why{margin:0 0 24px;color:var(--muted);max-width:52em}
h2{font-size:22px;font-weight:500;margin:38px 0 4px;text-wrap:balance}.sub{margin:0 0 14px;color:var(--muted);max-width:52em}
.four{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 40px}@media(max-width:760px){.four{grid-template-columns:minmax(0,1fr)}}.four>div{border-top:2px solid var(--fg);padding-top:8px;min-width:0}.four h3{font-size:18px;font-weight:500;margin:0 0 2px;line-height:1.2}.four p{margin:0 0 10px;color:var(--muted);font-size:14.5px}.four svg{width:100%;height:auto;display:block}
svg text{font:14.5px var(--disp);fill:var(--fg)}svg .v{font-weight:500}.l1{fill:var(--f0)}.l2{fill:var(--f2)}.l0{fill:var(--none)}.b1{fill:var(--f1)}.b2{fill:var(--f2)}.b0{fill:var(--none)}
.key{display:flex;flex-wrap:wrap;gap:6px 22px;font-size:14px;color:var(--muted);margin:0 0 10px}.mk{font-family:var(--mono)}
.scroll{overflow-x:auto;border-top:2px solid var(--fg);border-bottom:2px solid var(--fg)}table{border-collapse:collapse;width:100%;font:inherit;font-size:15px}th{text-align:left;font-weight:500;padding:8px 14px 8px 0;vertical-align:bottom}td{border-top:1px solid var(--rule);padding:9px 14px 9px 0;vertical-align:top;line-height:1.28}td b{font-weight:500}
.grid{min-width:640px}.grid td,.grid th{width:33%}.grid td{font-size:17px;font-weight:500;padding:14px 14px 14px 0}.grid td small,.grid th small{display:block;font-weight:400;font-size:14px;color:var(--muted);line-height:1.25}.grid tbody th{vertical-align:top;padding-top:16px}.grid td.x{color:var(--sig);border-left:3px solid var(--sig);padding-left:12px}
.pr{min-width:860px}.pr td:first-child{width:20%;color:var(--muted)}.pr td:nth-child(2){width:36%}.pr td.mk{width:30px}.ka td.mk{color:var(--sig)}.wh{color:var(--muted);font-size:14.5px}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 40px;margin-top:8px}@media(max-width:760px){.two{grid-template-columns:minmax(0,1fr)}}.two div{border-top:2px solid var(--fg);padding-top:7px}.two b{display:block;font-weight:500;font-size:17px}.two span{color:var(--muted)}
ul{margin:8px 0 0;padding-left:18px;max-width:62em;display:grid;gap:6px}details{border-top:1px solid var(--rule);margin-top:26px;padding-top:8px}summary{cursor:pointer;font-weight:500}summary:focus-visible{outline:2px solid var(--sig);outline-offset:2px}details ul{list-style:none;padding:0;font-size:14.5px}
</style>
<div class="sheet">
<p class="ey"><b>Draft</b> · sources read 2026-12-01, listed below with what was checked · applying reading research to code review is extrapolation, and marked</p>
<h1>The PR is not the bottleneck, human attention is</h1>
<p class="lead">And we're spending all our effort maximizing the wrong context window</p>
<p class="why">Machines can write faster than people can judge, and judging is the part left to people. So lay the work out for the reader.</p>
<div class="four">
<div><h3>What a change costs the person who reads it</h3><p>Time to review each one with care, at 200 lines an hour, the rate one study found effective.</p>@LINES<p style="margin-top:8px">The last is a real commit in this project, written by an agent. The times are arithmetic; nobody was timed, and the rate may not hold for hours on end.</p></div>
<div><h3>More at once, less found</h3><p>Share of planted defects found, 50 people. The small change always came first.</p>@SIZE<h3 style="margin-top:14px">The same defect, in a later file: less found</h3><p>One five-file change holding two defects. One group saw A's file first and B's last; the other, the reverse. Share who found each. The difference for B is too small to tell from chance.</p>@POS</div>
<div><h3>People judge their own understanding poorly</h3><p>How well a reader's sense of what they understood matches what they did. 1 would be perfect. 115 studies of reading; the bars below the first add each measured gain to it.</p>@KNOW</div>
<div><h3>The layout people liked most was read in the most pieces</h3><p>A privacy policy, 48 people, eyes tracked.</p><table><thead><tr><th>Layout</th><th>Liked</th><th>Reading</th></tr></thead><tbody><tr><td>All shown</td><td>least</td><td>attention fell away later on</td></tr><tr><td>Closed, titles only</td><td><b>most</b></td><td><b class="open">frequent skipping, most fragmented</b></td></tr><tr><td>Closed, one sentence each</td><td>middle</td><td>more coherent, fewer skips</td></tr></tbody></table><p style="margin-top:8px">No difference in comprehension was detected.</p></div>
</div>
<h2>What to show is one problem, with two readers</h2>
<p class="sub">A person deciding whether to open a section, and a model deciding whether to load a file, both choose before they know what is inside. This grid is reasoning, not a finding.</p>
<div class="scroll"><table class="grid"><thead><tr><th></th><th>The reader would ask</th><th>The reader would not know to ask</th></tr></thead><tbody><tr><th>Missing it is cheap</th><td>Reachable<small>a link, a file, a name</small></td><td>Leave it out<small>or leave it reachable</small></td></tr><tr><th>Missing it is costly</th><td>Closed, with what is at stake on the label<small>“2 claims nothing shows”, never “Details”</small></td><td class="x">Always shown<small>and put there by a script, because nobody present can know it was missed</small></td></tr></tbody></table></div>
<h2>Practices for a model, turned toward a person</h2>
<div class="key">@KEY</div>
<div class="scroll"><table class="pr"><thead><tr><th>For a model</th><th>For a person</th><th></th><th>What is known</th></tr></thead><tbody>@P</tbody></table></div>
<h2>The limit is real, and no one number says where it falls</h2>
<div class="two"><div><b>It depends on more than length</b><span>Who is reading, what they already hold, how hard it is, what it is for. Three to five things at once is the closest to a constant, and an expert's one thing is large</span></div><div><b>So measure it where the work is</b><span>Plant known defects in real changes. Record size, place and time, and whether each was found. The place the curve drops is your number</span></div></div>
<h2>Where this could be wrong</h2>
<ul><li><span class="open">Less can mean shallower.</span> People who learned from a synthesis knew less deeply, even when the facts were the same. Showing less is not the aim; showing what decides is.</li>
<li><span class="open">Smaller is not the same as split.</span> People found more in a small change than a large one. When one mixed change was split, they raised fewer false alarms, with no detectable gain in defects found.</li>
<li><span class="open">Doubt the famous numbers.</span> 200 to 400 lines as a limit of the mind, 70 to 90% of defects found, 23 minutes to refocus: a research agent could support none of them at source as usually quoted. The first two come from a vendor.</li>
<li><span class="open">Not measured:</span> that these practices together make people judge changes better. Nothing here has been tried as a whole.</li></ul>
<details><summary>Fifteen sources, one of them not checked directly</summary><ul><li><span class="mk">●</span> the figure was found in the source's own text or abstract · <span class="mk">○</span> reported by a research agent only; the source could not be opened again</li>@S</ul></details>
</div>
'''
rep={"@LINES":cost,"@SIZE":size,"@POS":pos,"@KNOW":know,"@KEY":"".join('<span><span class="mk">%s</span> %s</span>'%(m,e(t)) for t,m in KIND.values()),"@P":prow,"@S":srows}
for k in ("@LINES","@SIZE","@POS","@KNOW","@KEY","@P","@S"): T=T.replace(k,rep[k])
PAGE = T  # tools/build_site.py reads this
