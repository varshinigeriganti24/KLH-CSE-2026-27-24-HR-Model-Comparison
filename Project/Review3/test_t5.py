"""Offline tests for the hybrid T5 pipeline (no torch / no model needed)."""
import re, sys
sys.path.insert(0, ".")
try:
    from modules import t5_summarizer as T   # run from the project root
except ImportError:
    import t5_summarizer as T                # or next to the file

RESUME = """Aarav Mehta
aarav.mehta@example.com | +91 98765 43210

EDUCATION
- B.Tech — Computer Science and Engineering, Deccan Institute of Technology, Hyderabad.
- 2022–2026, CGPA: 8.4/10.
- Intermediate — MPC, Telangana State Board.
- 2020–2022, 87%.

TECHNICAL SKILLS
- Python, JavaScript
- SQL, Pandas, NumPy, PostgreSQL
- Machine Learning, Random Forest, Scikit-learn
- HTML, CSS, ReactJS
- Git, GitHub, Linux

EXPERIENCE
- Student Project Intern — Data Applications, Campus Innovation Lab.
- May 2025 – July 2025.
- Assisted with cleaning sample datasets, writing SQL queries and documenting project workflows.

PROJECTS
1. Customer Churn Prediction – Python, Pandas, Scikit-learn.
2. Student Result Dashboard – Python, SQL, ReactJS.
3. Personal Portfolio Website – HTML, CSS, JavaScript.

CERTIFICATIONS
1. Python Programming Fundamentals — Example Learning Academy (2025).
2. Introduction to Data Analytics — Example Learning Academy (2025).
3. Machine Learning Foundations — Example Learning Academy (2025).
"""

CODE = re.compile(r"\b(?:NAM|EDU|SKL|EXP|PRJ|CRT|STR)\d+\b")

class Stub:
    """Behaves like FLAN-T5 would when it is well-behaved; `mode` injects faults."""
    def __init__(self, mode="good", bad_section=None):
        self.mode, self.bad_section, self.calls = mode, bad_section, []
    def generate(self, facts_text, prefix="", max_new_tokens=96):
        self.calls.append((facts_text, prefix))
        codes = [c for c in CODE.findall(facts_text.split("\n", 1)[1])]
        good = prefix + " " + ", ".join(codes[:-1]) + (" and " if len(codes) > 1 else "") + codes[-1] + "."
        sec_code = codes[0][:3]
        if self.mode == "good":
            return good
        target = {"CRT": "certifications", "EDU": "education", "PRJ": "projects"}.get(sec_code)
        if self.bad_section and target != self.bad_section:
            return good
        if self.mode == "typo":      # the exact bug from the report: T5 re-types a provider
            return prefix + " Machine Learning Foundations – Examples Learning Academies (2025)."
        if self.mode == "graduate":
            return prefix + " " + " and ".join(codes) + " and has graduated."
        if self.mode == "drop":      # drops the last code
            return prefix + " " + " and ".join(codes[:-1]) + "."
        if self.mode == "leak":
            return "Write one sentence listing the candidate's education. " + " ".join(codes)
        if self.mode == "invent":
            return prefix + " " + " and ".join(codes) + " with a strong focus on data science."
        if self.mode == "dupe":
            return prefix + " " + " and ".join(codes + codes[:1]) + "."
        if self.mode == "badcode":
            return prefix + " " + " and ".join(codes) + " and CRT9."
        raise AssertionError(self.mode)

fails = 0
def check(name, cond, extra=""):
    global fails
    print(("PASS  " if cond else "FAIL  ") + name + (("  -> " + extra) if (extra and not cond) else ""))
    fails += (not cond)

# ---------- extraction sanity (existing function, untouched) -------------
info = T.extract_resume_info(RESUME)
check("extract: name", info.name == "Aarav Mehta", info.name)
check("extract: 5 sections", all([info.education, info.skills, info.experience, info.projects, info.certifications]))

# ---------- plans -------------------------------------------------------
plans = T.build_section_plans(info)
print("\nPLANS")
for p in plans: print(" ", p.key, p.slots, "| prefix:", p.prefix)
keys = [p.key for p in plans]
check("plans: 5 sections in order", keys == ["education","skills","experience","projects","certifications"], str(keys))
check("plans: education merged into 2 entries", len([c for c in plans[0].slots if c.startswith("EDU")]) == 2)
check("plans: all 3 certs present", sum(c.startswith("CRT") for c in plans[-1].slots) == 3)
check("plans: all 3 projects present", sum(c.startswith("PRJ") for p in plans for c in p.slots) == 3)
check("plans: model never sees real facts",
      not any(w in p.prompt + p.prefix for p in plans for w in ("Example Learning", "Deccan", "CGPA", "Python")))
check("plans: name goes in the forced prefix as a code", plans[0].prefix.startswith("NAM1's"))

# ---------- happy path --------------------------------------------------
print("\nHAPPY PATH")
stub = Stub("good")
res = T.summarize_resume(RESUME, summarizer=stub)
print(res.ai_summary, "\n source:", res.summary_source, "| sections:", res.section_sources)
check("happy: labelled flan-t5-base", res.summary_source == "flan-t5-base" and res.is_model_generated)
check("happy: all sections AI", set(res.section_sources.values()) == {"flan-t5-base"})
for exact in ["Example Learning Academy (2025)", "Python Programming Fundamentals — Example Learning Academy (2025)",
              "Introduction to Data Analytics — Example Learning Academy (2025)",
              "Machine Learning Foundations — Example Learning Academy (2025)",
              "Deccan Institute of Technology", "2022–2026, CGPA: 8.4/10", "2020–2022, 87%",
              "Aarav Mehta's education", "Customer Churn Prediction – Python, Pandas, Scikit-learn",
              "Student Result Dashboard – Python, SQL, ReactJS", "Personal Portfolio Website – HTML, CSS, JavaScript",
              "May 2025 – July 2025", "Campus Innovation Lab"]:
    check(f"happy: exact text kept: {exact[:45]}", exact in res.ai_summary)
check("happy: no 'Examples'/'Academies'", "Examples" not in res.ai_summary and "Academies" not in res.ai_summary)
check("happy: no graduation claim", not re.search(r"graduat", res.ai_summary, re.I))
check("happy: no leftover codes", not CODE.search(res.ai_summary))
check("happy: raw output shows codes (what T5 wrote)", "CRT1" in res.raw_model_output)

# ---------- adversarial: fault injection --------------------------------
print("\nFAULT INJECTION (every one must be rejected, nothing bad may reach ai_summary)")
for mode in ["typo", "graduate", "drop", "leak", "invent", "dupe", "badcode"]:
    r = T.summarize_resume(RESUME, summarizer=Stub(mode))
    ok = (r.summary_source == "rule-based template (T5 output rejected)"
          and not r.is_model_generated
          and "Examples" not in r.ai_summary and not re.search(r"graduat|focus", r.ai_summary, re.I)
          and not CODE.search(r.ai_summary))
    check(f"all-sections fault '{mode}' -> full rule-based fallback, honestly labelled", ok, r.summary_source)

r = T.summarize_resume(RESUME, summarizer=Stub("typo"))
print("\nFULL FALLBACK TEXT:\n ", r.ai_summary)
for frag in ["Python Programming Fundamentals — Example Learning Academy (2025)",
             "Introduction to Data Analytics — Example Learning Academy (2025)",
             "Machine Learning Foundations — Example Learning Academy (2025)",
             "Intermediate — MPC, Telangana State Board (2020–2022, 87%)",
             "Git, GitHub, Linux", "Customer Churn Prediction", "Student Result Dashboard", "Personal Portfolio Website"]:
    check("fallback is complete + exact: " + frag[:42], frag in r.ai_summary)

print("\nPER-SECTION FALLBACK (only the broken section is replaced)")
r = T.summarize_resume(RESUME, summarizer=Stub("typo", bad_section="certifications"))
print(r.ai_summary, "\n source:", r.summary_source, "\n sections:", r.section_sources, "\n unsupported:", r.unsupported_terms)
check("partial: label is hybrid", r.summary_source.startswith("hybrid: flan-t5-base"), r.summary_source)
check("partial: is_model_generated stays False (not pure T5)", r.is_model_generated is False and r.has_model_content)
check("partial: certifications marked rule-based", r.section_sources.get("certifications") == "rule-based")
check("partial: other sections marked flan-t5-base", r.section_sources.get("education") == "flan-t5-base")
check("partial: 'Examples' flagged", "Examples" in r.unsupported_terms and "Academies" in r.unsupported_terms)
check("partial: 'Examples' never in summary", "Examples" not in r.ai_summary)
check("partial: cert text still exact via fallback", "Example Learning Academy (2025)" in r.ai_summary)

T.ALLOW_PARTIAL_SECTION_FALLBACK = False
r = T.summarize_resume(RESUME, summarizer=Stub("typo", bad_section="certifications"))
check("partial OFF -> whole summary rejected", r.summary_source == "rule-based template (T5 output rejected)", r.summary_source)
T.ALLOW_PARTIAL_SECTION_FALLBACK = True

# ---------- validate_summary itself is still strict ----------------------
print("\nVALIDATOR STILL STRICT")
for bad in ["Introduction to Data Analytics — Examples Learning Academy (2025).",
            "Machine Learning Foundations – Examples Learning Academies (2025).",
            "The candidate is a graduate of Deccan Institute of Technology and knows Python and SQL well."]:
    kept, removed, echo = T.validate_summary(bad + " Extra padding words here.", RESUME, "", info)
    print(" ", bad[:60], "->", [(s[:25], b) for s, b in removed] or echo)
    check("validator rejects: " + bad[:50], bool(removed) or bool(echo))
kept, removed, echo = T.validate_summary(
    "Introduction to Data Analytics — Example Learning Academy (2025) is listed among the certifications.", RESUME, "", info)
check("validator accepts the exact original wording", not removed and not echo and kept)

# ---------- empty sections / edge cases --------------------------------
print("\nEDGE CASES")
SPARSE = "Riya Sen\n\nSKILLS\nPython, SQL\n\nCERTIFICATIONS\nData Basics — Sample Academy (2024)\n"
s = Stub("good")
r = T.summarize_resume(SPARSE + "x" * 5, summarizer=s)
print(" ", r.ai_summary)
check("sparse: only 2 sections sent to T5", len(s.calls) == 2, str(len(s.calls)))
check("sparse: empty sections not mentioned", "education" not in r.ai_summary.lower() and "projects" not in r.ai_summary.lower())

MANY = RESUME.replace("3. Machine Learning Foundations", "3. Machine Learning Foundations") + \
       "4. Cloud Basics — Example Learning Academy (2025)\n5. Data Visualisation — Example Learning Academy (2025)\n6. SQL Essentials — Example Learning Academy (2025)\n"
r = T.summarize_resume(MANY, summarizer=Stub("good"))
check("6 certifications -> all present across two sentences",
      all(t in r.ai_summary for t in ["Cloud Basics", "Data Visualisation", "SQL Essentials", "Python Programming Fundamentals"]))
check("6 certifications -> second chunk uses 'also include'", "certifications also include" in r.ai_summary)

class Boom:
    def generate(self, *a, **k): raise RuntimeError("model missing")
r = T.summarize_resume(RESUME, summarizer=Boom())
check("model crash -> honest rule-based fallback", r.summary_source == "rule-based template (T5 output rejected)" and "could not be run" in " ".join(r.warnings))
r = T.summarize_resume(RESUME, use_model=False)
check("use_model=False unchanged", r.summary_source == "rule-based template (model not used)")
r = T.summarize_resume("too short")
check("tiny text unchanged", r.ai_summary == "" and r.warnings)

# ---------- generate() plumbing with fake torch/transformers -------------
print("\nGENERATE() PLUMBING (fake torch + transformers; checks call shape only)")
import types
class FT:
    def __init__(s, rows, dtype="long"): s.rows, s.dtype = rows, dtype
    def to(s, d): return s
class FIn(dict):
    def to(s, d): return s
    input_ids = FT([[1, 2]])
fake_torch = types.ModuleType("torch")
fake_torch.cuda = types.SimpleNamespace(is_available=lambda: False)
fake_torch.full = lambda shape, v, dtype=None: FT([[v]], dtype)
fake_torch.cat = lambda ts, dim=1: FT([ts[0].rows[0] + ts[1].rows[0]])
class _NG:
    def __enter__(s): return s
    def __exit__(s, *a): return False
fake_torch.no_grad = lambda: _NG()
captured = {}
class FakeTok:
    def __call__(s, text, return_tensors=None, truncation=None, max_length=None, add_special_tokens=True):
        if not add_special_tokens:
            return types.SimpleNamespace(input_ids=FT([[11, 12, 13]], "long"))
        d = FIn(input_ids=FT([[5, 6]]), attention_mask=FT([[1, 1]])); return d
    def decode(s, ids, skip_special_tokens=True): return "decoded: " + str(ids)
class FakeModel:
    config = types.SimpleNamespace(decoder_start_token_id=0)
    def to(s, d): return s
    def eval(s): return s
    def generate(s, **kw): captured.update(kw); return [[0, 11, 12, 13, 99]]
fake_tf = types.ModuleType("transformers")
fake_tf.AutoTokenizer = types.SimpleNamespace(from_pretrained=lambda n: FakeTok())
fake_tf.AutoModelForSeq2SeqLM = types.SimpleNamespace(from_pretrained=lambda n: FakeModel())
sys.modules["torch"], sys.modules["transformers"] = fake_torch, fake_tf
m = T.T5ResumeSummarizer()
out = m.generate("prompt", prefix="The candidate's education includes", max_new_tokens=40)
check("generate: returns decoded text", out.startswith("decoded:"), out)
check("generate: decoder prefix = start token + prefix ids", captured["decoder_input_ids"].rows == [[0, 11, 12, 13]], str(captured.get("decoder_input_ids")))
check("generate: no repetition penalty / no_repeat_ngram", "repetition_penalty" not in captured and "no_repeat_ngram_size" not in captured)
check("generate: beam search, deterministic", captured["num_beams"] == 4 and captured["do_sample"] is False and captured["max_new_tokens"] == 40)
captured.clear(); m.generate("prompt")
check("generate: no prefix -> no decoder_input_ids", "decoder_input_ids" not in captured)

# ---------- regression: wrapped line + project descriptions (real-run bug) ----
print("\nWRAPPED-LINE / PROJECT-DESCRIPTION REGRESSION")
DESC = "Built an academic machine-learning project to explore customer data and predict possible churn using a Random Forest"
def proj_resume(layout):
    d = {"bullet": "- " + DESC + "\nclassifier.", "plain": DESC + "\nclassifier."}[layout]
    return (RESUME.split("PROJECTS")[0] + "PROJECTS\n"
            "Customer Churn Prediction | Python, Pandas, Scikit-learn\n" + d + "\n"
            "Student Result Dashboard | Python, SQL, ReactJS\n"
            "Personal Portfolio Website | HTML, CSS, JavaScript\n\nCERTIFICATIONS" + RESUME.split("CERTIFICATIONS")[1])
for layout in ("bullet", "plain"):
    inf = T.extract_resume_info(proj_resume(layout))
    check(f"[{layout}] wrapped line re-joined in extractor", any(l.endswith("Random Forest classifier.") for l in inf.projects), str(inf.projects))
    check(f"[{layout}] no stray 'classifier.' line", "classifier." not in inf.projects)
    pl = [p for p in T.build_section_plans(inf) if p.key == "projects"]
    check(f"[{layout}] exactly 3 project entries, 1 sentence", len(pl) == 1 and len(pl[0].slots) == 3, str([p.slots for p in pl]))
    r = T.summarize_resume(proj_resume(layout), summarizer=Stub("good"))
    check(f"[{layout}] description attached to its project, not a separate entry",
          "Scikit-learn (Built an academic machine-learning project" in r.ai_summary, r.ai_summary)
    check(f"[{layout}] sentence ends '...Random Forest classifier)'", "Random Forest classifier)" in r.ai_summary)
    fb = T.summarize_resume(proj_resume(layout), summarizer=Stub("typo")).ai_summary
    check(f"[{layout}] fallback lists the 3 titles, not descriptions", "Projects listed: Customer Churn Prediction | Python, Pandas, Scikit-learn; Student Result Dashboard" in fb and "Built an academic" not in fb, fb)
# must NOT over-merge: skills in lower-case, title after a bullet w/o full stop, 'iOS'
S = "Jo Lee\n\nSKILLS\nPython, SQL\npandas, numpy\niOS, Swift\n\nPROJECTS\n- Built a thing in Python\nStudent Dashboard | SQL\n"
inf = T.extract_resume_info(S)
check("no over-merge: lower-case skill lines kept apart", inf.skills[:3] == ["Python, SQL", "pandas, numpy", "iOS, Swift"], str(inf.skills))
check("no over-merge: next project title stays separate", "Student Dashboard | SQL" in inf.projects, str(inf.projects))
# title that merely starts with an -ing word must stay a title
inf = T.extract_resume_info("Jo Lee\n\nPROJECTS\nBuilding Management System | Java, SQL\nTracking Fitness App | Kotlin, Room, Firebase\n" )
check("'Building Management System | Java' is a title, not a description",
      len([c for c in T.build_section_plans(inf)[0].slots if c.startswith('PRJ')]) == 2, str(T.build_section_plans(inf)[0].slots))
# colon tidy
p0 = T.build_section_plans(T.extract_resume_info(RESUME))[0]
s_, probs, _ = T.check_section_draft("NAM1's education includes: EDU1, EDU2.", p0, T._SourceIndex(RESUME), "", [])
check("T5 colon after 'includes' tidied; still accepted", not probs and "includes B.Tech" in s_, f"{probs} {s_}")

print("\nRESULT:", "ALL TESTS PASSED" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
