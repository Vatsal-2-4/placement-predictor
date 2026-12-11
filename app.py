
from pathlib import Path
import json, joblib
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Placify AI | Placement Intelligence", page_icon="🎓", layout="wide")
st.markdown("""
<style>
:root{--bg:#090d1a;--panel:#121a2c;--panel2:#18233a;--line:#263653;--muted:#a9b6cc;--text:#f3f6ff;--cyan:#4de2d0;--violet:#9b8cff;--pink:#ff7b9c}
.stApp{background:radial-gradient(ellipse at 12% 0%,#17234a 0%,#0b1020 38%,#080c17 100%);color:var(--text)}
.block-container{padding:1.25rem 2rem 2rem;max-width:1600px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#111a2e,#0b1222);border-right:1px solid #263653}
[data-testid="stSidebar"] *{color:#eaf0ff}
[data-testid="stMetric"]{background:linear-gradient(145deg,#17243b,#10192b)!important;border:1px solid #2b3c5d!important;border-radius:17px;padding:16px 18px!important;box-shadow:0 8px 24px #0003;min-height:112px}
[data-testid="stMetricLabel"] p{color:#aab8d0!important;font-size:.86rem!important}
[data-testid="stMetricValue"]{color:#f6f8ff!important;font-weight:750}
[data-testid="stMetricDelta"]{color:var(--cyan)!important}
.stButton>button{border-radius:12px;border:1px solid #3d5b88;background:linear-gradient(100deg,#6558e8,#268fbc);color:white;font-weight:700;min-height:2.7rem}
.stButton>button:hover{border-color:#7df2e3;color:white;box-shadow:0 0 18px #4de2d044}
.stSelectbox>div>div,.stMultiSelect>div>div,.stNumberInput input{background:#172238!important;color:#f3f6ff!important;border:1px solid #30415f!important}
.stSlider [data-baseweb="slider"] div{color:#4de2d0}
label,.stMarkdown p,.stMarkdown li{color:#e2e9f8}
h1,h2,h3,h4{color:#f7f8ff!important;letter-spacing:-.02em}
[data-testid="stCaptionContainer"] p{color:#a9b6cc!important}
[data-testid="stAlert"]{background:#172a43;border:1px solid #2d5476;color:#dcecff;border-radius:13px}
[data-testid="stPlotlyChart"]{background:linear-gradient(145deg,#121c30,#0f1728);border:1px solid #263653;border-radius:16px;padding:8px}
[data-testid="stDataFrame"]{border:1px solid #263653;border-radius:14px;overflow:hidden}
hr{border-color:#263653}
.hero-title{font-size:2.3rem;font-weight:850;line-height:1.1;margin:0;color:#fff}
.hero-sub{font-size:1rem;color:#c7d4ec;margin-top:9px}
.eyebrow{color:#65e8dc;font-weight:800;letter-spacing:.16em;font-size:.72rem}
.panel{background:linear-gradient(145deg,#18243a,#10192a);border:1px solid #2b3d5e;border-radius:18px;padding:18px 20px;box-shadow:0 10px 28px #0002}
.panel p{color:#adbbd2;margin-bottom:0}
.tag{display:inline-block;background:#263b62;color:#bde9ff;border:1px solid #38547e;border-radius:999px;padding:4px 10px;font-size:.72rem;font-weight:800}
.smallmuted{color:#a9b6cc;font-size:.85rem}
div[data-testid="stRadio"] label{background:#17233a;border:1px solid #293d5f;border-radius:10px;padding:7px 10px;margin:3px 0}
</style>
""", unsafe_allow_html=True)

BASE=Path(__file__).parent
DATA=BASE/"data/placement_data.csv"; MODELS=BASE/"models"
@st.cache_data
def load_data(): return pd.read_csv(DATA)
@st.cache_resource
def load_models(): return joblib.load(MODELS/"placement_model.joblib"),joblib.load(MODELS/"salary_model.joblib")
df=load_data(); placement_model,salary_model=load_models()
metrics=json.loads((MODELS/"metrics.json").read_text())
FEATURES=["department","cgpa","tenth_pct","twelfth_pct","backlogs","internships","projects","certifications","aptitude_score","communication_score","technical_score","python","java","sql","ml","web_development","cloud","data_analytics"]
SKILLS={"python":"Python","java":"Java","sql":"SQL","ml":"Machine Learning","web_development":"Web Development","cloud":"Cloud","data_analytics":"Data Analytics"}
DEPTS=sorted(df.department.unique())
for key in ("tech_score","comm_score"):
    if key not in st.session_state: st.session_state[key]=None
if "last_prediction" not in st.session_state: st.session_state.last_prediction=None

def make_input(v):
    row={"department":v["department"],"cgpa":v["cgpa"],"tenth_pct":v["tenth"],"twelfth_pct":v["twelfth"],"backlogs":v["backlogs"],"internships":v["internships"],"projects":v["projects"],"certifications":v["certifications"],"aptitude_score":v["aptitude"],"communication_score":v["communication"],"technical_score":v["technical"]}
    for k,label in SKILLS.items(): row[k]=int(label in v["skills"])
    return pd.DataFrame([row])[FEATURES]

# Thirty technical MCQs, balanced across six domains
TECH=[
("Python","Which data structure stores unique, unordered elements?",["List","Tuple","Set","Dictionary"],2),
("Python","What is the average time complexity of dictionary lookup?",["O(1)","O(n)","O(log n)","O(n²)"],0),
("Python","Which keyword defines a function?",["func","def","function","lambda"],1),
("Python","What does len([2,4,6]) return?",["2","3","4","6"],1),
("Python","Which type is immutable?",["List","Dictionary","Set","Tuple"],3),
("SQL","Which clause filters rows before grouping?",["HAVING","WHERE","ORDER BY","GROUP BY"],1),
("SQL","Which clause filters grouped results?",["WHERE","LIMIT","HAVING","DISTINCT"],2),
("SQL","Which command removes a table definition?",["DELETE","TRUNCATE","DROP","UPDATE"],2),
("SQL","Which join returns only matching rows from both tables?",["INNER JOIN","LEFT JOIN","FULL JOIN","CROSS JOIN"],0),
("SQL","Which function counts rows?",["SUM()","COUNT()","AVG()","TOTAL()"],1),
("DSA","Which data structure follows FIFO?",["Stack","Queue","Heap","Tree"],1),
("DSA","Binary search requires data to be:",["Random","Sorted","Duplicated","Hashed"],1),
("DSA","What is the time complexity of binary search?",["O(n)","O(log n)","O(n log n)","O(1)"],1),
("DSA","Which traversal visits root, left, right?",["Inorder","Postorder","Preorder","Level order"],2),
("DSA","Which structure is commonly used for recursion?",["Queue","Stack","Graph","Hash table"],1),
("ML","Predicting house prices is a:",["Classification","Regression","Clustering","Association"],1),
("ML","Which algorithm is commonly used for clustering?",["K-Means","Logistic Regression","Naive Bayes","Linear Regression"],0),
("ML","Overfitting means a model:",["Is too simple","Fits training data but generalises poorly","Has no features","Always has high bias"],1),
("ML","Which split is commonly used to estimate generalisation?",["Training only","Holdout test set","Feature scaling","Data sorting"],1),
("ML","What does a confusion matrix summarise?",["Feature ranges","Classification outcomes","Missing values","Regression residuals"],1),
("DBMS","Which normal form removes partial dependency?",["1NF","2NF","3NF","4NF"],1),
("DBMS","A primary key must be:",["Nullable","Unique and non-null","Repeated","A text field"],1),
("DBMS","Which property means a transaction is all-or-nothing?",["Consistency","Isolation","Atomicity","Durability"],2),
("DBMS","A foreign key is used to:",["Encrypt rows","Link related tables","Sort records","Create backups"],1),
("DBMS","Which command changes existing records?",["INSERT","UPDATE","CREATE","GRANT"],1),
("Networks","HTTPS commonly uses which security protocol?",["TLS","FTP","ARP","DHCP"],0),
("Networks","Which device forwards packets between networks?",["Hub","Switch","Router","Repeater"],2),
("Networks","DNS is mainly used to:",["Assign MAC addresses","Resolve names to IP addresses","Encrypt files","Transfer email"],1),
("Networks","Which protocol provides reliable, connection-oriented transport?",["UDP","IP","TCP","ICMP"],2),
("Networks","What does an IP address identify?",["A network interface logically","A browser tab","A file type","A CPU core"],0)
]
COMM=[
("Clarity","You do not know an interview answer. What is the strongest response?",["Guess confidently","Stay silent","Be honest, explain what you know and how you would find out","Change the topic"],2),
("Teamwork","A teammate misses a deadline. What should you do first?",["Blame them publicly","Understand the blocker and agree on a recovery plan","Ignore it","Immediately leave the team"],1),
("Introduction","Which is the best opening for 'Tell me about yourself'?",["A long personal story","A concise summary of education, skills and relevant projects","Only hobbies","Only marks"],1),
("Professionalism","You disagree with an interviewer. You should:",["Argue loudly","Interrupt repeatedly","Respectfully explain your reasoning and listen","Refuse to answer"],2),
("Behavioural","A strong behavioural answer should include:",["A vague opinion","A relevant example and your specific contribution","Only a result","A memorised unrelated speech"],1),
("Listening","You receive a complex question. Best action?",["Interrupt immediately","Clarify the question briefly if needed","Ignore details","Change topic"],1),
("Adaptability","You are asked about a technology you have not used. You should:",["Claim expertise","Stop speaking","Be transparent and connect related knowledge","Blame the interviewer"],2),
("Conciseness","A professional answer is usually:",["Focused and relevant","As long as possible","Full of unexplained jargon","Unrelated but entertaining"],0),
("Conflict","Two teammates disagree on an approach. You should:",["Take sides immediately","Compare evidence and agree on a shared decision","Avoid all discussion","Escalate without discussion"],1),
("Feedback","You receive critical feedback. Best response?",["Become defensive","Ask for a specific example and improvement advice","Ignore it","Argue that you are always right"],1),
("Leadership","A project is falling behind. A good leader should:",["Hide the problem","Clarify priorities, owners and next steps","Blame the newest member","Cancel communication"],1),
("Time management","You have two urgent tasks. What helps most?",["Start both randomly","Clarify deadlines and impact, then prioritise","Do the easier one regardless","Wait for reminders"],1),
("Customer focus","A user reports a problem. First response?",["Dismiss it","Listen, clarify impact and confirm next steps","Promise an instant fix without checking","Blame the user"],1),
("Presentation","You notice the audience looks confused. You should:",["Speak faster","Pause, restate the key point and invite questions","Skip the rest","Criticise the audience"],1),
("Remote teamwork","A remote teammate is unresponsive. Best first step?",["Assume bad intent","Send a concise follow-up with context and a clear request","Remove them from the project","Complain publicly"],1),
("Ownership","You discover an error in your submitted work. You should:",["Hide it","Inform the relevant person and propose a correction","Blame software","Wait until someone finds it"],1),
("Integrity","You are asked to exaggerate your contribution. You should:",["Agree to impress","Describe your actual contribution accurately","Invent metrics","Avoid all questions"],1),
("Pressure","You feel overwhelmed by a deadline. Best response?",["Stop communicating","Break work into steps and communicate risks early","Make unrealistic promises","Ignore quality"],1),
("Questioning","You do not understand a task requirement. You should:",["Guess silently","Ask focused clarifying questions","Do unrelated work","Wait until delivery"],1),
("Negotiation","A teammate requests an unrealistic deadline. You should:",["Agree automatically","Explain constraints and propose a feasible timeline","Refuse without discussion","Ignore the request"],1),
("Interview nerves","You feel nervous before an interview. Helpful action?",["Avoid preparation","Use breathing, review key examples and arrive prepared","Memorise every sentence","Cancel automatically"],1),
("Career goals","Asked about your career goals, you should:",["Give an unrelated answer","Share a realistic direction linked to learning and contribution","Say you have no interest","Promise an executive role immediately"],1),
("Failure","Asked about a failure, you should:",["Claim you never fail","Explain context, learning and what you changed","Blame others only","Avoid answering"],1),
("Diversity","A colleague has a different working style. You should:",["Exclude them","Understand preferences and agree on shared ways of working","Mock the difference","Refuse collaboration"],1),
("Email etiquette","A professional email should have:",["No subject","Clear subject, concise context and specific action","All caps","Unrelated attachments"],1),
("Meeting skills","To make a meeting productive:",["Arrive without context","Know the objective and contribute relevant points","Speak over everyone","Avoid decisions"],1),
("Decision making","You need to choose between two solutions. Best approach?",["Choose randomly","Compare criteria, risks and evidence","Pick the newest","Avoid deciding forever"],1),
("Ethics","You notice confidential information shared in the wrong channel. You should:",["Forward it widely","Limit further sharing and notify the appropriate owner","Post it publicly","Ignore all risk"],1),
("Learning","You need to learn a new tool quickly. You should:",["Avoid using it","Set a goal, use reliable resources and practise on a small task","Pretend to know it","Wait indefinitely"],1),
("Closing","At the end of an interview, a good step is:",["Leave without thanks","Thank the interviewer and ask a relevant closing question","Demand an offer","Criticise the process"],1)
]

def plot_theme(fig):
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#e7edff",margin=dict(l=18,r=18,t=55,b=18),title_font_size=17)
    return fig

page=st.sidebar.radio("PLACIFY WORKSPACE",["Overview","AI Predictor","Technical Assessment","Communication Assessment","Skill Intelligence","Company Insights","Student Support","Model Lab"])
st.sidebar.markdown("---")
st.sidebar.markdown("**YOUR READINESS CHECK-IN**")
st.sidebar.metric("Technical assessment",f"{st.session_state.tech_score:.0f}/100" if st.session_state.tech_score is not None else "Not completed")
st.sidebar.metric("Communication assessment",f"{st.session_state.comm_score:.0f}/100" if st.session_state.comm_score is not None else "Not completed")
st.sidebar.markdown("<div class='smallmuted'>Placify AI · Academic prototype</div>",unsafe_allow_html=True)

def header(kicker,title,sub):
    st.markdown(f"<div class='eyebrow'>{kicker}</div><h1 style='margin:.15rem 0 .25rem'>{title}</h1><p class='smallmuted'>{sub}</p>",unsafe_allow_html=True)

# Dataset provenance is disclosed in the Model Lab and README rather than as a persistent banner.

if page=="Overview":
    st.markdown("""
    <div class="panel" style="display:flex;align-items:center;gap:24px;padding:28px 30px;margin-bottom:22px;background:linear-gradient(120deg,#111c34,#182b4b 58%,#123d50);">
      <div style="width:112px;height:112px;min-width:112px;border-radius:50%;border:3px solid #b9d4f5;background:linear-gradient(145deg,#f8fbff,#dbeafe);display:flex;align-items:center;justify-content:center;box-shadow:0 0 28px #4de2d044;">
        <div style="text-align:center;color:#16345b;line-height:1.05;"><div style="font-size:2rem;font-weight:900;letter-spacing:-2px;">BMS</div><div style="font-size:.55rem;font-weight:800;letter-spacing:.08em;">IT&M</div></div>
      </div>
      <div>
        <div class="eyebrow">BMS INSTITUTE OF TECHNOLOGY & MANAGEMENT</div>
        <h1 class="hero-title" style="margin-top:8px;">Placify AI</h1>
        <p class="hero-sub">AI-powered college placement analytics and prediction dashboard</p>
        <p style="color:#d7e5f8;margin-top:12px;">Turn preparation into progress — assess, analyze, predict and improve.</p>
      </div>
    </div>
    """,unsafe_allow_html=True)
    st.write("")
    c=st.columns(4)
    c[0].metric("Student records",f"{len(df):,}")
    c[1].metric("Synthetic placement rate",f"{df.placed.mean()*100:.1f}%")
    c[2].metric("Average package",f"{df.loc[df.placed==1,'salary_lpa'].mean():.2f} LPA")
    c[3].metric("Highest package",f"{df.salary_lpa.max():.2f} LPA")
    st.markdown("### Explore your workspace")
    cards=[
      ("01 · PREDICT","AI Placement Predictor","Explore an estimated outcome and salary using your profile.","🧭"),
      ("02 · ASSESS","Technical Assessment","Test Python, SQL, DSA, ML, DBMS and networking basics.","💻"),
      ("03 · PRACTISE","Communication Assessment","Practise professional judgement and interview scenarios.","🎤"),
      ("04 · IMPROVE","Skill Intelligence","Explore skill coverage and your assessment scores.","🚀")]
    cols=st.columns(4)
    for col,(tag,title,desc,ico) in zip(cols,cards):
        with col: st.markdown(f"<div class='panel'><span class='tag'>{tag}</span><h2 style='font-size:2rem;margin:.7rem 0'>{ico}</h2><h3>{title}</h3><p>{desc}</p></div>",unsafe_allow_html=True)
    st.markdown("### Placement snapshot")
    depts=st.multiselect("Filter departments",DEPTS,default=DEPTS)
    view=df[df.department.isin(depts)]
    a,b=st.columns(2)
    with a:
        x=view.groupby("department",as_index=False).placed.mean(); x["Placement rate (%)"]=x.placed*100
        st.plotly_chart(plot_theme(px.bar(x,x="department",y="Placement rate (%)",text_auto=".1f",title="Placement rate by department",color="Placement rate (%)",color_continuous_scale="Teal")),use_container_width=True)
    with b:
        x=view.groupby("year",as_index=False).placed.mean(); x["Placement rate (%)"]=x.placed*100
        st.plotly_chart(plot_theme(px.line(x,x="year",y="Placement rate (%)",markers=True,title="Placement trend across academic years")),use_container_width=True)
    st.markdown("### Your four-step journey")
    st.markdown("<div class='panel'>① <b>Assess</b> your technical and communication skills　 →　② <b>Analyze</b> skill gaps　 →　③ <b>Predict</b> a model estimate　 →　④ <b>Improve</b> with a focused action plan</div>",unsafe_allow_html=True)

elif page=="AI Predictor":
    header("PERSONAL READINESS","AI Placement Predictor","Enter a profile to explore the model's illustrative placement and salary estimates.")
    l,r=st.columns(2)
    with l:
        dept=st.selectbox("Department",DEPTS)
        cgpa=st.slider("CGPA",5.0,10.0,7.5,.05)
        tenth=st.slider("10th percentage",45.0,100.0,80.0)
        twelfth=st.slider("12th percentage",45.0,100.0,78.0)
        backlogs=st.number_input("Active backlogs",0,5,0)
        internships=st.number_input("Internships",0,5,1)
        projects=st.number_input("Projects",0,8,2)
        certifications=st.number_input("Certifications",0,10,2)
    with r:
        aptitude=st.slider("Aptitude score",0.0,100.0,70.0)
        communication=st.slider("Communication score",0.0,100.0,float(st.session_state.comm_score if st.session_state.comm_score is not None else 70))
        technical=st.slider("Technical score",0.0,100.0,float(st.session_state.tech_score if st.session_state.tech_score is not None else 70))
        skills=st.multiselect("Skills you can demonstrate",list(SKILLS.values()),default=["Python","SQL"])
        st.markdown("<div class='panel'><span class='tag'>ASSESSMENT SYNC</span><h3>Bring your practice scores</h3><p>Complete the two assessments and their latest scores will be available as starting values here.</p></div>",unsafe_allow_html=True)
    profile={"department":dept,"cgpa":cgpa,"tenth":tenth,"twelfth":twelfth,"backlogs":backlogs,"internships":internships,"projects":projects,"certifications":certifications,"aptitude":aptitude,"communication":communication,"technical":technical,"skills":skills}
    if st.button("Generate my profile analysis",type="primary",use_container_width=True):
        row=make_input(profile); prob=float(placement_model.predict_proba(row)[0,1]); salary=float(salary_model.predict(row)[0])
        st.session_state.last_prediction={"prob":prob,"salary":salary,"profile":profile}
    if st.session_state.last_prediction:
        out=st.session_state.last_prediction
        st.markdown("### Your model estimate")
        a,b,c=st.columns(3); a.metric("Placement probability",f"{out['prob']*100:.1f}%"); b.metric("Estimated package",f"{max(0,out['salary']):.2f} LPA"); c.metric("Readiness band","Strong" if out["prob"]>=.75 else "Developing" if out["prob"]>=.5 else "Needs focus")
        gauge=go.Figure(go.Indicator(mode="gauge+number",value=out["prob"]*100,number={"suffix":"%","font":{"color":"#f4f6ff"}},title={"text":"Estimated probability","font":{"color":"#dce6ff"}},gauge={"axis":{"range":[0,100],"tickcolor":"#aab8d0"},"bar":{"color":"#4de2d0"},"bgcolor":"#17243a","bordercolor":"#344766","steps":[{"range":[0,50],"color":"#3b2439"},{"range":[50,75],"color":"#3a3453"},{"range":[75,100],"color":"#164b4b"}]}))
        st.plotly_chart(plot_theme(gauge),use_container_width=True)
        p=out["profile"]; actions=[]
        if p["cgpa"]<7.5: actions.append("Build consistent academic habits and strengthen core subjects.")
        if p["internships"]==0: actions.append("Seek an internship, virtual experience or industry-oriented project.")
        if p["projects"]<2: actions.append("Build and document at least two demonstrable projects.")
        if p["aptitude"]<65: actions.append("Practise quantitative aptitude, logical reasoning and timed problem solving.")
        if p["communication"]<65: actions.append("Practise concise STAR-format answers and mock interviews.")
        if p["technical"]<65: actions.append("Revise fundamentals and practise coding or subject-based questions.")
        if not p["skills"]: actions.append("Choose a technical skill path and build evidence through projects.")
        if not actions: actions.append("Maintain your preparation and tailor projects and interview practice to target roles.")
        st.markdown("### Suggested next steps")
        for a in actions: st.markdown(f"- {a}")
        st.caption("A model estimate is not a guarantee, and changing one input does not necessarily produce a monotonic probability because the model uses multiple interacting features.")

elif page=="Technical Assessment":
    header("30 QUESTIONS · 6 DOMAINS","Technical Skills Assessment","Python · SQL · Data Structures · Machine Learning · DBMS · Computer Networks")
    st.progress(1.0)
    with st.form("tech_assessment"):
        answers=[]
        for i,(topic,question,opts,correct) in enumerate(TECH):
            st.markdown(f"**Q{i+1:02d} · {topic}**")
            answers.append(st.radio(question,opts,key=f"tech_{i}",index=None))
        submitted=st.form_submit_button("Submit technical assessment",type="primary",use_container_width=True)
    if submitted:
        if any(a is None for a in answers): st.warning("Please answer all 30 questions before submitting.")
        else:
            score=sum(a==q[2][q[3]] for a,q in zip(answers,TECH)); pct=score/30*100
            st.session_state.tech_score=pct
            st.success(f"Assessment complete — {score}/30 correct ({pct:.1f}%).")
            st.metric("Technical score",f"{pct:.1f}%")
            breakdown=[]
            for topic in dict.fromkeys(q[0] for q in TECH):
                ix=[i for i,q in enumerate(TECH) if q[0]==topic]
                correct=sum(answers[i]==TECH[i][2][TECH[i][3]] for i in ix)
                breakdown.append({"Domain":topic,"Correct":correct,"Questions":len(ix),"Score (%)":correct/len(ix)*100})
            st.plotly_chart(plot_theme(px.bar(pd.DataFrame(breakdown),x="Domain",y="Score (%)",text_auto=".0f",range_y=[0,100],title="Your domain-wise score",color="Score (%)",color_continuous_scale="Teal")),use_container_width=True)
            with st.expander("Review correct answers"):
                for i,q in enumerate(TECH):
                    st.write(f"Q{i+1}. {q[1]} — **{q[2][q[3]]}**")
            st.caption("This is a practice quiz created for the prototype; it is not a validated technical certification.")

elif page=="Communication Assessment":
    header("30 QUESTIONS · PROFESSIONAL SCENARIOS","Communication & Interview Assessment","Evaluate judgement across clarity, teamwork, adaptability, professionalism and workplace communication.")
    with st.form("comm_assessment"):
        answers=[]
        for i,(topic,question,opts,correct) in enumerate(COMM):
            st.markdown(f"**Q{i+1:02d} · {topic}**")
            answers.append(st.radio(question,opts,key=f"comm_{i}",index=None))
        submitted=st.form_submit_button("Submit communication assessment",type="primary",use_container_width=True)
    if submitted:
        if any(a is None for a in answers): st.warning("Please answer all 30 questions before submitting.")
        else:
            score=sum(a==q[2][q[3]] for a,q in zip(answers,COMM)); pct=score/30*100
            st.session_state.comm_score=pct
            st.success(f"Assessment complete — {score}/30 best responses ({pct:.1f}%).")
            st.metric("Communication practice score",f"{pct:.1f}%")
            if pct>=80: st.success("Strong scenario judgement. Continue practising concise, specific examples.")
            elif pct>=60: st.info("Developing. Review the explanations and practise structured responses.")
            else: st.warning("Use the review to identify areas for improvement and practise with mock scenarios.")
            with st.expander("Review suggested responses"):
                for i,q in enumerate(COMM): st.write(f"Q{i+1}. {q[1]} — **{q[2][q[3]]}**")
            st.caption("This scenario quiz measures selected-choice practice performance, not actual spoken communication ability.")

elif page=="Skill Intelligence":
    header("SKILL DEVELOPMENT","Skill Intelligence","Explore skill coverage in the synthetic cohort and review your assessment progress.")
    dept=st.selectbox("Cohort",["All departments"]+DEPTS)
    sub=df if dept=="All departments" else df[df.department==dept]
    cov=pd.DataFrame({"Skill":[SKILLS[k] for k in SKILLS],"Coverage (%)":[sub[k].mean()*100 for k in SKILLS]})
    a,b=st.columns([1.5,1])
    with a: st.plotly_chart(plot_theme(px.bar(cov.sort_values("Coverage (%)"),x="Coverage (%)",y="Skill",orientation="h",text_auto=".1f",title=f"Skill coverage · {dept}",color="Coverage (%)",color_continuous_scale="Teal")),use_container_width=True)
    with b:
        st.markdown("<div class='panel'><span class='tag'>YOUR CHECK-IN</span><h3>Assessment progress</h3></div>",unsafe_allow_html=True)
        st.metric("Technical assessment",f"{st.session_state.tech_score:.0f}%" if st.session_state.tech_score is not None else "Not taken")
        st.metric("Communication assessment",f"{st.session_state.comm_score:.0f}%" if st.session_state.comm_score is not None else "Not taken")
    st.markdown("### Skill-building ideas")
    for title,desc in [("Programming","Practise problem solving and build a small application."),("Data and SQL","Work with a dataset, write joins and explain your analysis."),("Machine learning","Train and evaluate a model with a documented experiment."),("Cloud and deployment","Deploy a project and document the architecture.")]:
        st.markdown(f"<div class='panel' style='margin-bottom:10px'><b>{title}</b><p>{desc}</p></div>",unsafe_allow_html=True)

elif page=="Company Insights":
    header("RECRUITMENT EXPLORATION","Company Insights","Explore illustrative hiring volume and salary summaries in the generated dataset.")
    placed=df[df.placed==1]
    comp=placed.groupby("company",as_index=False).agg(hires=("student_id","count"),avg_package=("salary_lpa","mean"),max_package=("salary_lpa","max")).sort_values("hires",ascending=False)
    a,b=st.columns(2)
    a.plotly_chart(plot_theme(px.bar(comp,x="company",y="hires",title="Illustrative hiring volume",text_auto=True,color="hires",color_continuous_scale="Teal")),use_container_width=True)
    b.plotly_chart(plot_theme(px.bar(comp,x="company",y="avg_package",title="Average package by company (LPA)",text_auto=".2f",color="avg_package",color_continuous_scale="Purples")),use_container_width=True)
    st.dataframe(comp.rename(columns={"company":"Company","hires":"Hires","avg_package":"Average package (LPA)","max_package":"Highest package (LPA)"}),use_container_width=True,hide_index=True)
    st.caption("Company names and hiring figures are synthetic examples, not actual recruiter data.")

elif page=="Student Support":
    header("COHORT SUPPORT VIEW","Student Support Indicators","Rule-based indicators identify records that may warrant further review in this synthetic dataset.")
    st.warning("This is a simple rule-based demonstration, not a validated risk score or judgement about individual students.")
    r=df.copy()
    r["support_flags"]=((r.cgpa<7).astype(int)+(r.technical_score<60).astype(int)+(r.aptitude_score<60).astype(int)+(r.communication_score<60).astype(int)+(r.internships==0).astype(int)+(r.projects<2).astype(int)+(r.backlogs>0).astype(int))
    threshold=st.slider("Minimum number of support flags",1,7,3)
    flagged=r[r.support_flags>=threshold].sort_values("support_flags",ascending=False)
    a,b=st.columns(2); a.metric("Records meeting threshold",len(flagged)); b.metric("Share of cohort",f"{len(flagged)/len(r)*100:.1f}%")
    st.dataframe(flagged[["student_id","department","cgpa","backlogs","internships","projects","aptitude_score","communication_score","technical_score","support_flags"]],use_container_width=True,hide_index=True)

else:
    header("MODEL EVALUATION","Model Lab","Review holdout metrics for the synthetic demonstration dataset.")
    st.warning("Dataset note: this prototype uses synthetic student records. These metrics are illustrative and are not validated real-world placement results.")
    a,b,c,d=st.columns(4)
    a.metric("Accuracy",f"{metrics['accuracy']*100:.1f}%")
    b.metric("Balanced accuracy",f"{metrics['balanced_accuracy']*100:.1f}%")
    c.metric("ROC–AUC",f"{metrics['roc_auc']:.3f}")
    d.metric("F1 score",f"{metrics['f1']*100:.1f}%")
    cm=np.array(metrics["confusion_matrix"])
    fig=px.imshow(cm,text_auto=True,x=["Predicted · Not placed","Predicted · Placed"],y=["Actual · Not placed","Actual · Placed"],color_continuous_scale="Teal",title="Placement classifier · confusion matrix")
    st.plotly_chart(plot_theme(fig),use_container_width=True)
    x,y=st.columns(2); x.metric("Salary MAE",f"{metrics['salary_mae_lpa']:.2f} LPA"); y.metric("Salary R²",f"{metrics['salary_r2']:.3f}")
    st.markdown("<div class='panel'><b>How to read these metrics</b><p>Accuracy is the overall share of correct classifications. Balanced accuracy averages recall across classes. ROC–AUC measures ranking ability across thresholds. F1 combines precision and recall. Salary MAE is the average absolute prediction error in LPA; R² summarises explained variation on the test subset.</p></div>",unsafe_allow_html=True)
