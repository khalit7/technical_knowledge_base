"""The root step: take the old map and its three tools off the root, now that they live on this page.
Checks first, always: every old text must occur exactly once, every file to delete must exist, every repointed link count must match.
  python3 root_change.py                      dry run: only checks, writes nothing (exit 1 on a problem)
  python3 root_change.py --apply --id <id>    applies, all or nothing; <id> is this page's Notion id (32 hex digits)
  --kb <folder>                               work on a copy of technical_knowledge_base/ instead
Not done here, see root_change.md: pages.json, OWNERS.md, Notion, planning notes (.md) that name an old tab, and rebuilding."""
import argparse, json, os, re, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--apply', action='store_true'); ap.add_argument('--id', default=''); ap.add_argument('--kb', default=os.path.normpath(os.path.join(here, '../../../..')))
a = ap.parse_args()
if a.apply and not re.fullmatch(r'[0-9a-f]{32}', a.id): sys.exit('--apply needs --id with 32 hex digits')
NEW = a.id or 'NEW_PAGE_ID'
ROOTID = '3c65c17b0d0d81048ae0dd14ac399b4d'
S = 'engineering_foundations/topic_swe_and_system_design/'; R = S + 'src/'; P = R + 'parts/'; DB = 'engineering_foundations/topic_databases/'
SERV = 'systems_and_performance/topic_inference_and_serving/'
MAP = '{{Systems: the map and the numbers|n:@ID@}}'
E = []   # (group, file, old, new)
def e(g, f, old, new): E.append((g, f, old, new.replace('@ID@', NEW), False))
def alt(g, f, old, new): E.append((g, f, old, new.replace('@ID@', NEW), True))   # may be done already: the old text once, or the new text there

# (a) the root's own sentences
H = P + '10_header.html'; M = P + '39_tab_more.html'
e('a', H, " Tabs: Advanced (the topic's old map, kept whole while the course is built), Scale simulator, Numbers to know and Case files (tools that move to the course's read-last page).", " The map of all the walls, the Scale simulator, Numbers to know and the Case files are on the course's last page, " + MAP + ".")
e('a', H, "plus 20 in closed asides; Advanced tab 26 min, plus 3.", "plus 20 in closed asides.")
e('a', H, '<button role="tab" data-t="t-adv" aria-selected="false">Advanced</button><button role="tab" data-t="t-sim" aria-selected="false">Scale simulator</button><button role="tab" data-t="t-num" aria-selected="false">Numbers to know</button><button role="tab" data-t="t-cases" aria-selected="false">Case files</button>', '')
e('a', P + '20_read_a.html', "The other tabs are optional reference material; this lesson never needs them.", "The other tab is optional further reading; this lesson never needs it.")
e('a', P + '20_read_b.html', "for this page&rsquo;s Numbers to know tab)", "for the course&rsquo;s {{Numbers to know|n:@ID@}})")
e('a', P + '20_read_h.html', "(not Amazon&rsquo;s AWS Lambda),, price page read 2026-12-19, in the Numbers to know tab)", "(not Amazon&rsquo;s AWS Lambda), price page read 2026-12-19, in {{Numbers to know|n:@ID@}})")
e('a', P + '20_read_i.html', [' Lessons marked <span class="st">coming</span> are not written yet; those marked <span class="st">being rebuilt</span> link to an existing page that is being rebuilt as that lesson, so it does not yet read like this one. Reading times are added as each lesson is rebuilt.', ' The page to read last, marked <span class="st">coming</span>, is not published yet.'], '')   # before and after lesson 14 was published
e('a', P + '20_read_i.html', 'Systems: the map and the numbers: given a problem, which blocks, in which order, and at what cost? The walls and their fixes on one screen, the Scale simulator, Numbers to know and the Case files. <span class="st">coming</span>', MAP + ': given a problem, which blocks, in which order, and at what cost? The walls and their fixes on one screen, the Scale simulator, Numbers to know and the Case files. <span class="small mute">(21 min)</span>')
e('a', M, '<div class="n">{{Scale simulator|#t-sim}}</div>', '<div class="n">{{Scale simulator|n:@ID@}}</div>')
e('a', M, 'About 15 min to explore. When: after Steps 1 to 3.', 'About 15 min to explore, on the course\'s last page. When: after lesson 6.')
e('a', M, '<div class="n">{{Numbers to know|#t-num}}</div>', '<div class="n">{{Numbers to know|n:@ID@}}</div>')
e('a', M, 'About 10 min, then as a reference. When: alongside Step 6.', 'About 10 min, then as a reference. When: with lesson 14.')
e('a', M, '<div class="n">{{Case files|#t-cases}}</div><p>Real outages and redesigns, each mapped to one of the six steps. <span class="rt">About 20 min. When: after Step 4.', '<div class="n">{{Case files|n:@ID@}}</div><p>Real outages and redesigns, each with the wall it met. <span class="rt">About 20 min. When: after lesson 11.')
e('a', M, "this page's method (Step 6), ", MAP + ", ")
e('a', M, 'The engine layer under Step 5: serving engines, KV cache management, batching and routing in depth. <span class="rt">39 min, plus 15. When: after Step 5.', 'The engine layer under the model box: serving engines, KV cache management, batching and routing in depth. <span class="rt">39 min, plus 15. When: after lesson 13.')
e('a', M, 'the depth behind Step 2. <span class="rt">29 min. When: after Step 2.', 'the depth behind lesson 2. <span class="rt">29 min. When: after lesson 2.')
e('a', M, 'the wire under Step 1 and the streaming in Step 5. <span class="rt">34 min. When: after Step 1.', 'the wire under section 2 and the streaming in section 5. <span class="rt">34 min. When: after this lesson.')
e('a', M, 'About 30 min. When: after Step 4.', 'About 30 min. When: after lesson 13.')
e('a', M, 'the quality side of the SLOs in Step 4.', "the quality side of lesson 12's SLOs.")
e('a', M, "with a simulator; the source of Step 5's KV cache facts. <span class=\"rt\">About 27 min (estimated from length). When: after Step 5.", 'with a simulator. <span class="rt">About 27 min (estimated from length). When: after lesson 13.')
e('a', M, '27 and 27 min. When: optional, after Step 5.', '27 and 27 min. When: optional, after lesson 13.')
e('a', M, '2 h in all. When: after Steps 2 to 4.', '2 h in all. When: after lessons 6, 7 and 11.')
e('a', M, 'About 15 min. When: with Step 4.', 'About 15 min. When: with lesson 11.')
e('a', M, 'About 15 min each. When: with Steps 4 and 5.', 'About 15 min each. When: with lessons 7 and 14.')
e('a', M, 'carry Step 5 into practice', 'carry lesson 13 into practice')
e('a', M, 'about 12 h for the book. When: after Step 5, alongside DDIA.', 'about 12 h for the book. When: after lesson 13, alongside DDIA.')
e('a', M, "When: with DDIA's consistency chapters and after Step 4.", "When: with DDIA's consistency chapters, after lessons 10 and 11.")
e('a', M, '<h3>On this page</h3>', "<h3>On the course's last page</h3>")
alt('a', M, 'The ten existing pages below are being rebuilt as lessons; their reading times are left off until each is rebuilt, because their old headers no longer agree with each other.', 'The ten older pages below are now lessons; their reading times are in that list.')
alt('a', M, '<span class="rt">Becomes lesson 14.', '<span class="rt">Lesson 14.')
alt('a', P + '20_read_c.html', 'lesson 2, coming, owns this', 'lesson 2 owns this')
e('a', S + 'README.md', 'Tabs: Reading, Scale simulator, Numbers to know, Case files (33 real architectures and outages), Further reading.', 'Tabs: Reading, Further reading; the map, the Scale simulator, Numbers to know and the Case files are on `the_map_and_the_numbers/`.')

# (b) units that had no home yet
L6 = S + 'capacity_planning_and_performance/'; SQ = S + 'queues_streams_and_async_work/src/parts/'
anchor = '<p><b>The worked instance.</b> Four copies of the app'
e('b 69 71 72 77', L6 + 'src/parts/20_read_e.html', anchor, '<p><b>What it asks of the app.</b> Any copy must be able to answer any request, so nothing another copy would need may stay in one copy\'s memory: the app is <b>stateless</b>. What must be remembered between two requests, such as who is signed in (the <b>session</b>), lives in the database, in a store all copies share, or in a signed token the browser sends each time. And the balancer itself must not become the one box whose death stops everything: it runs as a pair with a spare, or a cloud provider runs it for you.</p>\n' + anchor)
slog = '<p class="slogan">Index the queries you run, and read the plan to check.</p>'
e('b 89', S + 'database_behind_a_service/src/parts/20_read_c.html', slog, slog + '\n<p>Often "the database is slow" ends with one missing index. So read the slow query\'s plan before you buy a bigger machine.</p>')
e('b 124', SQ + '30_tab_adv_c.html', '<li>Embedding an uploaded document (tens of seconds)</li>', '<li>Preparing an uploaded document (tens of seconds): extract its text, cut it into pieces, and compute an embedding for each piece (a list of numbers that stands for its meaning, used later to find the passages that fit a question)</li>')
cs = 'For the running example the weights alone are 72.66 GB.'
e('b 204', SERV + 'llm_serving_in_production/src/parts/20_read_e.html', cs, cs + ' (In 16-bit numbers a 70-billion-parameter model is 140 GB, more than one 80 GB H100 holds, so one replica then spans several GPUs, and all of them must be free and loaded before it can start.)')
orca = 'one operating point of its evaluation, not a typical gain.'
e('b 215', SERV + 'continuous_batching/src/parts/20_read_d.html', orca, orca + ' Anyscale reported up to 23 times the throughput of naive static batching, together with vLLM\'s memory management ({{Anyscale, 2023|https://www.anyscale.com/blog/continuous-batching-llm-inference}}): a single benchmark by an interested party, so read it as "large", not as a constant.')
gw = '(any router can trade cost for quality; a good one does it better than a coin).</p>'
e('b 224', 'agents_and_retrieval/topic_agentic_frameworks/gateways_and_routing/src/parts/20_read_e.html', gw, gw + '\n<p>The same router is also a way to degrade: when the strong model is slow, full or down, it can send everybody to the small one, if it has room: a worse answer instead of none.</p>')

# (c) where two lessons disagreed
G = P + '20_read_g.html'; HH = P + '20_read_h.html'
e('c', G, 'a new one in 1.6 s (repeats 1.23, 1.89 and 1.62 s; spread 0.41).', 'a new one in 1.6 s (three kills: 1.23, 1.89 and 1.62 s; spread 0.41; lesson 10&rsquo;s ten kills took 0.8 to 1.4 s).')
e('c', G, 'Every read traced and sent to Jaeger: p50', 'Every read traced and sent to Jaeger (tracing alone, 2,000 reads): p50')
e('c', HH, '(run (g); section 4&rsquo;s separate run gave 0.71 without tracing)', '(run (g): tracing alone, 2,000 reads; section 4&rsquo;s separate run gave 0.71 without tracing)')
e('c', S + 'observability/src/parts/20_read_e.html', 'Keeping every trace adds another @CT_P50@ ms,', 'Keeping every trace, on top of the log line and the metrics, adds another @CT_P50@ ms,')
e('c', G, 'its parts waited 45.0 s (Kafka&rsquo;s default session timeout) before another reader took them over,', 'its parts waited 45.0 s (Kafka&rsquo;s default session timeout) until the replacement&rsquo;s first event (lesson 8 measured 46.0 s of silence),')
e('c', HH, '3.2 ms against 2.1 ms when a commit waits only for its own machine&rsquo;s disk,', '3.2 ms against 2.1 ms when a commit waits only for its own machine&rsquo;s disk (3.6 and 3.0 in lesson 9&rsquo;s run),')
e('c', G, '999 of 1,000 reads from the replica right after a write were stale, in every repeat;', 'Of 1,000 reads from the replica right after a write, 999 of the 999 that could be old were old, in every repeat (the first write set the value that was already there);')
e('c', HH, 'stale reads (999 of 1,000 right after a write);', 'stale reads (right after a write, 999 of the 999 that could be old);')
e('c', G, 'most likely the retries queued for the app&rsquo;s pool of 10 connections in front of the slowed replies and timed out there (inferred: the run did not measure the wait for the pool).', 'most attempts gave up while still in line for one of the app&rsquo;s 10 connections (this run did not count them; lesson 11&rsquo;s did: about three in four).')
e('c', HH, 'most likely the retries queued for the app&rsquo;s pool of 10 connections and timed out there (inferred: the run did not measure the wait for the pool)', 'most attempts gave up while still in line for one of the app&rsquo;s 10 connections (counted in lesson 11)')

# (d) two references to the old map's steps, and one in Advanced E
e('d', SQ + '30_tab_adv_g.html', " (the parent root's Step 5).", '.')
e('d', SQ + '30_tab_adv_c.html', 'The parent root\'s Step 3 ("Slow work leaves the request path", {{Topic: swe-and-system-design|n:' + ROOTID + '}}) is the five-minute version.', "This page's Reading tab teaches the job queue from the start; the outbox and event logs are now lesson 8.")
e('d', SQ + '30_tab_adv_c.html', "on the parent root, 5 PDF uploads among 30 chat messages made chat messages wait up to 3 seconds that should have waited none (the root's Step 3, {{Topic: swe-and-system-design|n:" + ROOTID + '}}).', 'in an illustration, 5 PDF uploads among 30 chat messages made chat messages wait up to 3 seconds that should have waited none.')

# (f) other pages: sentences that send the reader to "the root" for something that is now on this page
RT = '{{Topic: swe-and-system-design|n:' + ROOTID + '}}'
def lk(t): return '{{' + t + '|n:' + ROOTID + '}}'
def ln(t): return '{{' + t + '|n:@ID@}}'
def more(page, old, new, name=RT):   # a Further reading card: the link and what it says
    e('f', page + '/src/parts/39_tab_more.html', '<div class="n">' + name + '</div><p>' + old, new)
card = '<div class="n">' + MAP + '</div><p>'
L0 = 'The course\'s root and lesson 0: the app, the world it runs in, and the map of the lessons.'
more(S + 'reliability_engineering', 'Lesson 0 and the course map. Its Case files hold 33 real outages and designs, many cited here; its Scale simulator has a retry storm to switch on. <span class="rt">About 39 min, plus 20.</span>', card + 'The course\'s last page. Its Case files hold 33 real outages and designs, many cited here. <span class="rt">Reading: 21 min.</span>')   # the simulator has no retry storm
more(S + 'ml_system_design', L0 + ' Its tabs: Scale simulator', card + 'The course\'s last page. Its tabs: Scale simulator')
more(S + 'distributed_systems_fundamentals', 'The course\'s root and lesson 0: the app, the world it runs in, the map of the lessons, and the tabs Numbers to know', card + 'The course\'s last page: all the walls on one map, and the tabs Numbers to know')
more(S + 'partitions_clocks_and_consensus', L0 + ' Its Case files hold the outages named here.', card + 'The course\'s last page. Its Case files hold the outages named here.')
more(S + 'observability', 'The course\'s start, with its map and the case files of', card + 'The course\'s last page, with the case files of')
more(S + 'system_design_case_studies', 'The course\'s root: the app, its lessons, the numbers to know and the case files (Discord, Slack, Twitter, Instagram, Stripe). <span class="rt">About 39 min. When: to see where a lesson belongs.</span>', card + 'The course\'s last page: every wall on one map, the numbers to know and the case files (Discord, Slack, Twitter, Instagram, Stripe). <span class="rt">Reading: 21 min. When: after this lesson.</span>')
more(S + 'testing_and_quality', 'The app and one message through it; the course\'s map and its order. Its tabs: Scale simulator (one request to an LLM chat product followed from 1 user to 10M), Numbers to know, Case files. <span class="rt">39 min</span></p></div>', '<div class="n">' + lk('Lesson 0, Topic: swe-and-system-design') + '</div><p>The app and one message through it; the lessons and their order. <span class="rt">39 min</span></p></div>\n<div class="sp">' + card + 'The course\'s last page. Its tabs: Scale simulator (one request to an LLM chat product followed from 1 user to 10M), Numbers to know, Case files. <span class="rt">Reading: 21 min</span></p></div>', lk('Lesson 0, Topic: swe-and-system-design'))
e('f', S + 'testing_and_quality/src/parts/39_tab_more.html', "(lesson 0's Case files tab)", '(the ' + ln('Case files') + ' tab of the course\'s last page)')
more(DB[:-1], 'The sibling root: the same chat product from one server to ten million users, the system around the database, and the Numbers to know tab. <span class="rt">About 21 minutes.</span>', '<div class="n">' + RT + '</div><p>The sibling root: the same chat product, one message followed through the system around the database. <span class="rt">39 min.</span> Its last page, ' + MAP + ', holds the Numbers to know tab. <span class="rt">21 min.</span>')
more(DB + 'storage_engines_and_indexes', 'Its Numbers to know tab owns', card + 'Its Numbers to know tab owns')
more(DB + 'scaling_a_database', 'Its <b>Case files</b> tab holds', card + 'Its <b>Case files</b> tab holds')
more(DB + 'query_planning_and_performance', 'Its Numbers to know tab has', card + 'Its Numbers to know tab has')
e('f', DB + 'nosql_in_practice/src/parts/39_tab_more.html', lk('Topic: swe-and-system-design, Case files'), ln('Systems: the map and the numbers, Case files'))
e('f', DB + 'nosql_in_practice/src/parts/39_tab_more.html', 'About 39 minutes per case.', 'About 20 minutes for all the cases.')
e('f', S + 'capacity_planning_and_performance/src/parts/20_read_h.html', '(root case file, "The first Monday of the year', "(the course's " + ln('case file') + ', "The first Monday of the year')
e('f', S + 'database_behind_a_service/src/parts/30_tab_adv_a.html', "the rate was the old root's estimate", "the rate is the estimate in the course's " + ln('Numbers to know'))
e('f', DB + 'running_postgres_in_production/src/parts/39_tab_more.html', lk('Topic: swe-and-system-design, Case files tab'), ln('Systems: the map and the numbers, Case files tab'))
e('f', DB + 'running_postgres_in_production/src/parts/20_read_b.html', lk("SWE topic's Case files tab"), ln("system design course's Case files tab"))
e('f', DB + 'query_planning_and_performance/src/parts/20_read_g.html', 'the Numbers to know tab of ' + RT + ' works the same 21 queries at a 2 ms zone-to-zone round trip into 43 ms.', 'the Numbers to know tab of ' + MAP + ' works the same 21 queries at a 2 ms zone-to-zone round trip into 42 ms.')
e('f', DB + 'caching/src/parts/20_read_f.html', '(<span class="ill">illustrative</span>, the ' + lk("system design root's Step 2") + ' example)', '(<span class="ill">illustrative</span>)')
e('f', DB + 'caching/src/parts/20_read_c.html', 'for this page or for the ' + lk("system design root's Numbers to know") + ' on the same laptop.', 'for this page or for the first version of the system design course\'s ' + ln('Numbers to know') + ', on the same laptop.')
J = DB + 'caching/src/parts/24_js_rd_ladder.js'
e('f', J, "/p/" + ROOTID + "'", "/p/@ID@'")
e('f', J, "'64-byte lines, tens of KB per core','hardware',a('measured, M1 Pro (Numbers to know)',SWE)", "'64-byte lines, tens of KB per core','hardware','measured on an M1 Pro laptop, October 2026'")
e('f', J, "'MBs per core cluster','hardware',a('measured, M1 Pro (Numbers to know)',SWE)", "'MBs per core cluster','hardware','measured on an M1 Pro laptop, October 2026'")
e('f', J, "a('measured, M1 Pro, 512 MiB working set',SWE)", "'measured on an M1 Pro laptop, October 2026, 512 MiB working set'")
for part, tail in (('20_read_c.html', lk('Case files') + ' tab, "Trillions'), ('20_read_d.html', lk('Numbers to know') + ' tab), so'), ('20_read_g.html', lk('Case files') + ', "Trillions')):
    e('f', DB + 'nosql_in_practice/src/parts/' + part, "the system design page's " + tail, "the system design course's " + tail.replace(ROOTID, NEW))
e('f', DB + 'src/parts/20_read_c.html', lk('Numbers to know') + ' tab of the system design page has both', ln('Numbers to know') + ' tab of the system design course has both')
SI = DB + 'storage_engines_and_indexes/src/parts/'
e('f', SI + '20_read_b.html', "the system design page's Numbers to know tab", 'the ' + ln('Numbers to know') + " tab of the system design course")
e('f', SI + '20_read_g.html', "and the system design page's " + lk('Numbers to know'), "and the system design course's " + ln('Numbers to know'))
e('f', SI + '20_read_g.html', "to the system design page's " + lk('Numbers to know'), "to the system design course's " + ln('Numbers to know'))
e('f', SI + '20_read_g.html', '0.98 ns measured on the system design page', '0.98 ns measured on an M1 Pro laptop')
e('f', SI + '20_read_g.html', '0.067 ms over loopback (system design page)', '0.067 ms over loopback (the same laptop, October 2026)')
A = L6 + 'src/parts/30_tab_adv_a.html'
e('f', L6 + 'src/parts/20_read_g.html', 'the root\'s case file "A peak', 'the course\'s ' + ln('case file') + ' "A peak')
e('f', L6 + 'src/parts/20_read_h.html', 'and the course root (Vantage', 'and the course\'s ' + ln('Numbers to know') + ' (Vantage')
e('f', A, '(root ' + lk('Case files'), '(the course\'s ' + ln('Case files'))
e('f', A, "(the course root's Numbers to know) while", "(the course's " + ln('Numbers to know') + ') while')
e('f', A, "the course root's example: 1,000 reads", 'an illustrative example: 1,000 reads')
e('f', A, 'The course root\'s Scale simulator calls this "cold cache"; Facebook', 'Facebook')   # the simulator never had it
e('f', A, 'root Case files: "DNS', "the course's " + ln('Case files') + ': "DNS')
e('f', A, 'fix the query first (the course root)', 'fix the query first (lesson 2)')
e('f', A, "(the course root's Numbers to know: a new", "(the course's " + ln('Numbers to know') + ': a new')
e('f', A, "the course root's Scale simulator defaults", "the defaults of the course's " + ln('Scale simulator'))
e('f', A, "2,315 connections, the root's figure for streams", '2,315 connections, the ' + ln('Numbers to know') + ' estimate for streams')
e('f', A, "derived from the root's estimate inputs", 'derived from the inputs of the ' + ln('Numbers to know') + ' estimate')
e('f', A, "are in the course root's " + lk('Numbers to know'), "are in the course's " + ln('Numbers to know'))
e('f', A, "planned from the course root's figures instead of measurements", "planned from the figures of the course's " + ln('Scale simulator') + ' instead of measurements')
e('f', A, "the root's Scale simulator with background", 'the simulator with background')
e('f', A, "sized by the root's estimate at 56 GPUs", 'sized by the ' + ln('Numbers to know') + ' estimate at 56 GPUs')
e('f', S + 'database_behind_a_service/src/parts/30_tab_adv_a.html', "the old root's Numbers to know presets", "presets of the first version of the course's " + ln('Numbers to know'))
e('f', S + 'distributed_systems_fundamentals/src/parts/28_js_cap.js', "from the parent's Numbers to know", "from the course's Numbers to know")
e('f', S + 'distributed_systems_fundamentals/src/parts/30_tab_adv_a.html', "see the parent's " + lk('Numbers to know'), "see the course's " + ln('Numbers to know'))
e('f', S + 'distributed_systems_fundamentals/src/parts/30_tab_adv_a.html', "the parent's " + lk('Case files') + ' for GitHub', "the course's " + ln('Case files') + ' for GitHub')
Q5 = S + 'latency_and_queueing/src/parts/30_tab_adv_a.html'
e('f', Q5, "The old root's Scale simulator flagged a component as hot at 70% and its suggested fixes stopped at 60% (<code>src/sim/model.py</code> of the topic root:", "The course's " + ln('Scale simulator') + ' flags a component as hot at 70% and its suggested fixes stop at 60% (<code>src/sim/model.py</code> of the course\'s last page:')
e('f', Q5, "from the old root's Scale simulator)", 'from the ' + ln('Scale simulator') + ')')
e('f', Q5, "7 of the root's 4-vCPU", "7 of the simulator's 4-vCPU")
MA = S + 'ml_system_design/src/parts/'
e('f', MA + '25_js_rd_arch.js', "(drawer adapted from the parent root's 22_js_rd_one.js)", '(drawer adapted from the old course map)')
e('f', MA + '29_js_rd_lat.js', "parent's Scale simulator", "the course's Scale simulator")
e('f', MA + '36_js_sc_serve.js', "the parent's chat assistant", "the course's estimate for a chat assistant")
e('f', MA + '30_tab_adv_a.html', "use the course root's chat-assistant shape", 'use the shape of a chat assistant')
e('f', MA + '30_tab_adv_a.html', 'from the ' + lk('course root') + ')', "from the estimate in the course's " + ln('Numbers to know') + ')')
e('f', MA + '30_tab_adv_a.html', 'high-level design, deep dives) from ' + RT, 'high-level design, deep dives) from ' + MAP)
e('f', MA + '30_tab_adv_b.html', "the course root's shared figures", "the figures of the course's " + ln('Scale simulator'))
e('f', MA + '30_tab_adv_b.html', "the course root's asynchronous pattern", "lesson 7's pattern")
e('f', MA + '30_tab_adv_b.html', 'the course root\'s Case files, "Three', "the course's " + ln('Case files') + ', "Three')
e('f', MA + '30_tab_adv_b.html', "the course root's figure) at", 'from ' + ln('Numbers to know') + ') at')
e('f', MA + '30_tab_adv_c.html', "the course root's Case files, \"A monitoring", "the course's " + ln('Case files') + ', "A monitoring')
OB = S + 'observability/src/parts/'
e('f', OB + '27_js_rd_c.js', "parent root\\'s estimate", 'estimate in Numbers to know')
e('f', OB + '30_tab_adv_b.html', "from the parent root's " + lk('Case files tab'), "from the course's " + ln('Case files'))
e('f', OB + '30_tab_adv_b.html', "at 10 million messages a day (the parent root's estimate) nobody", "at 10 million messages a day (the estimate in the course's " + ln('Numbers to know') + ') nobody')
e('f', OB + '30_tab_adv_b.html', "(10 million messages a day is the parent root's estimate;", "(10 million messages a day is the estimate in the course's " + ln('Numbers to know') + ';')
PA = S + 'partitions_clocks_and_consensus/src/parts/30_tab_adv_a.html'
e('f', PA, "The running example is the course root's LLM chat product (" + RT + ')', "The running example is the course's LLM chat product (" + RT + ')')
e('f', PA, "The course root's " + lk('How a senior engineer reasons') + ' section says the same.', "The course's last page asks the same question of every copy ({{Side by side: how old may a copy be?|n:@ID@#mp-old}}).")
e('f', PA, "the course root's advice stands", "the course's advice stands")
e('f', PA, '"gh-2018-10" in the parent\'s ' + lk('Case files'), '"gh-2018-10" in the course\'s ' + ln('Case files'))
e('f', PA, "(the parent's Case files hold several)", "(the course's " + ln('Case files') + ' hold several)')
e('f', PA, '(egress prices in Numbers to know)', '(egress prices in ' + ln('Numbers to know') + ')')
e('f', PA, '"aws-2025-dns" in the parent\'s Case files', '"aws-2025-dns" in the course\'s ' + ln('Case files'))
e('f', PA, '"discord-2023" in Case files', '"discord-2023" in the ' + ln('Case files'))
e('f', PA, '"notion-2021" in the parent\'s ' + lk('Case files'), '"notion-2021" in the course\'s ' + ln('Case files'))
e('f', SQ + '30_tab_adv_e.html', "at least 100 worker slots: the parent root's example)", 'at least 100 worker slots)')
e('f', SQ + '30_tab_adv_e.html', "The parent root's " + lk('Case files') + ' tab', "The course's " + ln('Case files') + ' tab')
e('f', S + 'streams_and_events/src/parts/30_tab_adv_a.html', "The parent root's " + lk('Numbers to know'), "The course's " + ln('Numbers to know'))
RE = S + 'reliability_engineering/src/parts/30_tab_adv_b.html'
e('f', RE, "At the parent root's 10 million messages a day", "At 10 million messages a day (the estimate in the course's " + ln('Numbers to know') + ')')
e('f', RE, 'The parent ' + RT + ' Step 4 (in its Advanced tab) is the five-minute version of this subject.', "The course's last page, " + MAP + ', puts this subject in one row of its map (wall 13).')
e('f', RE, "in the root's " + lk('Case files'), "in the course's " + ln('Case files'))
e('f', RE, "The parent's example figures; product", 'Example figures; product')
e('f', RE, "The parent's " + lk('Numbers to know') + ' tab', "The course's " + ln('Numbers to know') + ' tab')
for a_, b_ in (("The root's Case files hold real ones", 'hold real ones'), ("(the root's Case files: Shopify", ': Shopify'), ("jitter: the root's Case files include", 'include'), ("outage in the root's Case files: a health", ': a health'), ("the root's Case files hold four", 'hold four'), ("(2011, in the root's Case files)", ')')):
    e('f', RE, a_, a_.replace("The root's Case files", "The course's " + ln('Case files')).replace("the root's Case files", "the course's " + ln('Case files')))
CS = S + 'system_design_case_studies/src/parts/'
e('f', CS + '30_tab_adv_b.html', "the parent root's method and constants (" + lk('Topic: swe-and-system-design, Step 6 and Numbers to know') + ')', "the course's method and constants (" + ln('Systems: the map and the numbers') + ', its Advanced tab and Numbers to know)')
e('f', CS + '30_tab_adv_b.html', 'quoted on the root: scope', "also in the Reading tab: scope")
e('f', CS + '30_tab_adv_b.html', "uses the parent root's " + lk('Numbers to know'), "uses the course's " + ln('Numbers to know'))
e('f', CS + '30_tab_adv_b.html', '<b>Peak over average:</b> the root uses 2', '<b>Peak over average:</b> the course\'s estimate uses 2')
e('f', CS + '30_tab_adv_b.html', '(root, ' + lk('Case files: Twitter 2013'), '(' + ln('Case files: Twitter 2013'))
e('f', CS + '30_tab_adv_b.html', "500 requests a second, the root's illustrative default", '500 requests a second, an illustrative default')
e('f', CS + '30_tab_adv_b.html', "4 vCPU; root Numbers), planned at half a benchmark (the root's derating)", '4 vCPU; ' + ln('Numbers to know') + "), planned at half a benchmark (our margin; the calculator in Numbers to know halves a GPU's figure the same way)")
for part, t in (('c', 'Instagram 2012'), ('f', 'Twitter 2013')): e('f', CS + f'30_tab_adv_{part}.html', '(root ' + lk('Case files: ' + t), '(' + ln('Case files: ' + t))
e('f', CS + '30_tab_adv_e.html', '; root ' + lk('Case files: Discord 2023'), '; ' + ln('Case files: Discord 2023'))
e('f', CS + '30_tab_adv_e.html', '(root ' + lk('Case files: Slack 2021'), '(' + ln('Case files: Slack 2021'))
e('f', CS + '30_tab_adv_k.html', "from the root's " + lk('Case files'), "from the course's " + ln('Case files'))
for part in 'cd': e('f', SERV + f'llm_serving_in_production/src/parts/20_read_{part}.html', 'a case file on ' + RT, 'a case file on ' + MAP)

# (e) scripts that read num_data.json
e('e', R + 'lesson0/l0_numbers.py', '  ../num/num_data.json       the Numbers', '  ../../the_map_and_the_numbers/src/num/num_data.json  the Numbers')
e('e', S + 'system_design_case_studies/src/recompute.py', "os.path.join(here, '..', '..', 'src', 'num', 'num_data.json')", "os.path.join(here, '..', '..', 'the_map_and_the_numbers', 'src', 'num', 'num_data.json')")
e('e', R + 'lesson0/l0_numbers.py', "os.path.join(HERE, '..', 'num', 'num_data.json')", "os.path.join(HERE, '..', '..', 'the_map_and_the_numbers', 'src', 'num', 'num_data.json')")
e('e', L6 + 'src/lab6/l6_data.py', 'os.path.join(COURSE, "src/num/num_data.json")', 'os.path.join(COURSE, "the_map_and_the_numbers/src/num/num_data.json")')
e('e', L6 + 'src/lab6/l6_data.py', '                             src/num/num_data.json (m7i.xlarge', '                             the_map_and_the_numbers/src/num/num_data.json (m7i.xlarge')

# the root's browser check: without the tabs that left
C = R + 'check_stages.mjs'
e('check', C, "const STAGES = ['stg-map'];", 'const STAGES = [];')
e('check', C, "() => 'sx-l0-walls', [null], null],\n  ['t-adv', 'rd-est-card', 'rd-est-ctl', () => 'sx-est', ['avg', 'peak'], null]];", "() => 'sx-l0-walls', [null], null]];")
e('check', C, "  // the old map's stage (Fig. 1), now in the Advanced tab: autoplay on view\n  await tab(p, 't-adv'); if (width === 1400) await splits('t-adv');\n", '')
e('check', C, "  // flows stop off screen\n  await p.$eval('#rd-senior', e => e.scrollIntoView({ block: 'start' })); await wait(800);\n", "  // flows stop off screen\n")
e('check', C, "  await tab(p, 't-adv'); await p.$$eval('#t-adv details', ds => ds.forEach(d => d.open = true)); await audit('advanced', 't-adv');\n", '')
e('check', C, "for (const t of ['t-sim', 't-more'])", "for (const t of ['t-more'])")
e('check', C, "ANIMS.concat([['t-cases', 'cf-an', 'cf-an-ctl'], ['t-num', 'nm-bud-card', 'nm-bud-ctl']])", 'ANIMS')
e('check', C, "  await tab(p, 't-adv');\n  for (const id of STAGES) { await p.$eval", "  for (const id of STAGES) { await p.$eval")
CUT = [(C, "  // the two grouped replays (rollout rule 3a)", "  for (const t of [")]   # from the first text up to the second

GONE = [P + x for x in '''28_js_rd_est.js 31_tab_sim.html 31_js_sim_dia.js 31_js_sim_model.js 31_js_sim_ui.js 32_tab_num.html 32_js_num_data.js 32_js_num.js 33_tab_cases.html 33_js_cases_0data.js 33_js_cases_anim.js
33_js_cases_main.js 30_tab_adv_a.html 30_tab_adv_b.html 30_tab_adv_c.html 30_tab_adv_d.html 30_tab_adv_e.html 30_tab_adv_f.html 30_tab_adv_g.html 30_tab_adv_z.html 22_js_rd_cards.js 25_js_s3.js 26_js_sc_map.js'''.split()] + [R + x for x in ('num', 'sim', 'cases', 'read')]
# links whose text names a moved tab: file, how many
LINKS = {
    'engineering_foundations/topic_databases/scaling_a_database/src/parts/20_read_b.html': 2,
    'engineering_foundations/topic_databases/scaling_a_database/src/parts/20_read_f.html': 1,
    'engineering_foundations/topic_databases/scaling_a_database/src/parts/20_read_g.html': 1,
    'engineering_foundations/topic_databases/scaling_a_database/src/parts/20_read_h.html': 1,
    'engineering_foundations/topic_databases/scaling_a_database/src/parts/20_read_i.html': 5,
    'engineering_foundations/topic_swe_and_system_design/distributed_systems_fundamentals/src/parts/20_read_h.html': 1,
    'engineering_foundations/topic_swe_and_system_design/partitions_clocks_and_consensus/src/parts/30_tab_adv_a.html': 1,
}
KEYS = {   # page: {unit id: the new key}; every key stands on the changed page
    DB[:-1] + '/': {'467': "the same chat product, one message followed through the system around the database"},
    DB + 'query_planning_and_performance/': {'385': "systems: the map and the numbers its numbers to know tab has"},
    DB + 'running_postgres_in_production/': {'363': "systems: the map and the numbers, case files tab the"},
    DB + 'scaling_a_database/': {'426': "its case files tab holds the notion, figma, instagram, discord, shopify"},
    DB + 'storage_engines_and_indexes/': {'370': "its numbers to know tab owns the full latency list"},
    S: {'480': "push traffic through the design and switch building blocks on and off", '481': "to explore, on the course's last page", '482': "when: after lesson 6.", '485': "when: with lesson 14.", '486': "case files real outages and redesigns, each with the wall it met.", '487': "when: after lesson 11.", '489': {'label': 'fat', 'note': 'retired navigation: it described the old reading order and map'}, '494': "when: after lesson 2.", '498': "when: after lesson 13.", '504': "when: after lesson 13.", '517': "designing system architectures : systems: the map and the numbers , system design case studies", '521': "the engine layer under the model box", '522': "when: after lesson 13.", '524': "when: after lesson 2.", '525': "the wire under section 2 and the streaming in section 5.", '526': "when: after this lesson.", '530': "when: after lesson 13.", '531': "the quality side of lesson 12's slos", '532': "the kv cache managed like operating-system memory pages", '534': "when: after lesson 13.", '537': "when: optional, after lesson 13.", '551': "when: after lessons 6, 7 and 11.", '553': "when: with lesson 11.", '556': "when: with lessons 7 and 14.", '572': "when: after lesson 13, alongside ddia.", '577': "consistency chapters, after lessons 10 and 11."},
    L6: {'244': "a new tcp plus tls 1.3 connection costs 16 ms"},
    S + 'distributed_systems_fundamentals/': {'13': "the running example is the course's llm chat product", '62': "their changes are your outages (the course's", '498': "all the walls on one map, and the tabs numbers to know", '499': {'label': 'fat', 'note': 'retired navigation: it described the old reading order and map'}},
    S + 'ml_system_design/': {'142': "use lesson 7's pattern", '376': "its tabs: scale simulator"},
    S + 'observability/': {'49': "three outages from the course's case files", '64': "at 10 million messages a day (the estimate in"},
    S + 'partitions_clocks_and_consensus/': {'13': "the running example is the course's llm chat product", '20': "side by side: how old may a copy be?", '62': "their changes are your outages (the course's"},
    S + 'queues_streams_and_async_work/': {'8': "teaches the job queue from the start", '61': "the course's numbers to know tab", '399': "must be bounded and shed load early"},
    S + 'reliability_engineering/': {'37': "example figures; product", '40': "the course's numbers to know tab", '436': "its case files hold 33 real outages and designs", '437': "puts this subject in one row of its map"},
    S + 'streams_and_events/': {'21': "the course's numbers to know tab"},
    S + 'system_design_case_studies/': {'13': "the course's method and constants", '33': "also in the reading tab: scope 3 to", '48': "estimate uses 2 as an illustrative", '232': "slack's january 2021 outage ("},
}
LINK = re.compile(r'(\{\{[^{}|]*(?:Numbers to know|Case [Ff]iles?|Scale simulator)[^{}|]*\|n:)' + ROOTID + r'(?=\}\})')

files, first, problems, n = {}, {}, [], 0
def get(f):
    if f not in files:
        try: files[f] = first[f] = open(os.path.join(a.kb, f), encoding='utf-8', newline='').read()
        except OSError: files[f] = ''; problems.append(f'missing file {f}')
    return files[f]
done = 0
for g, f, old, new, either in E:
    old = next((o for o in old if o in get(f)), old[0]) if isinstance(old, list) else old
    c = get(f).count(old)
    if c == 0 and either and new in get(f): done += 1; continue
    if c != 1: problems.append(f'({g}) {f}: found {c} times: {old[:90]!r}'); continue
    if '\u2014' in new: problems.append(f'em-dash in {f}')
    files[f] = files[f].replace(old, new); n += 1
for f, x, y in CUT:
    t = get(f); i = t.find(x); j = t.find(y, i)
    if t.count(x) != 1 or j < 0: problems.append(f'(cut) {f}: {x[:60]!r}'); continue
    files[f] = t[:i] + t[j:]; n += 1
links = 0
for f, want in LINKS.items():
    files[f], c = LINK.subn(lambda m: m[1] + NEW, get(f)); links += c
    if c != want: problems.append(f'(links) {f}: {c} links, expected {want}')
for f in GONE:
    if not os.path.exists(os.path.join(a.kb, f)): problems.append(f'(remove) not there: {f}')
# the ledgers: the root's units that left get their new page and key (root_units.json); units elsewhere whose words changed get a new key
units = 0
def ledger(page, change):
    global units
    f = page + 'src/ledger.json'; L = json.loads(get(f) or '[]'); byid = {str(u['id']): u for u in L}
    for i, d in change.items():
        if i not in byid: problems.append(f'(ledger) {f}: no unit {i}'); continue
        byid[i].update(d); units += 1
    files[f] = json.dumps(L, indent=1, ensure_ascii=False) + '\n'
moved = {}
for o in json.load(open(os.path.join(here, 'root_units.json'), encoding='utf-8')):
    moved[str(o['id'])] = {'label': 'owned:' + o['page'], 'key': o['key'], 'where': ''} if o['page'] else {'label': 'fat', 'note': 'left with the old map: ' + o['why']}
for page, change in KEYS.items(): ledger(page, {**(moved if page == S else {}), **{i: (k if isinstance(k, dict) else {'key': k}) for i, k in change.items()}})
stay = [P + x for x in sorted(os.listdir(os.path.join(a.kb, P))) if x.endswith('.html') and P + x not in GONE]
for f in stay:
    for w in re.findall(r'being rebuilt|>coming<|, coming,|Becomes lesson \d+', get(f)): problems.append(f'WAIT: {f} still says "{w}" (lesson 14 must be published and its line updated first)')
hard = [p for p in problems if not p.startswith('WAIT')]
print(f'{n} of {len(E) + len(CUT)} edits match once ({done} more were done already), {links} links to repoint in {len(LINKS)} files, {len(GONE)} parts and folders to remove, {units} ledger units; {sum(t != first.get(f) for f, t in files.items())} files changed; {len(hard)} problems')
for p in problems: print(' -', p)
if not a.apply: sys.exit(1 if hard else 0)
if problems: sys.exit('nothing written')
changed = [f for f, t in files.items() if t != first.get(f)]
for f in changed: open(os.path.join(a.kb, f), 'w', encoding='utf-8', newline='').write(files[f])
for f in GONE:
    p = os.path.join(a.kb, f); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
print('applied; now rebuild:', *sorted({f.split('/src/')[0] for f in changed if '/src/' in f}), sep='\n  ')
