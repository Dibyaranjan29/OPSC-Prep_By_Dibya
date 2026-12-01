import os, hmac
import streamlit as st
from database import read, write, bulk

st.set_page_config(page_title='OPSC Prep', page_icon='📚', layout='wide')
st.markdown("""
    <style>
        #MainMenu {
            visibility: hidden;
        }

        footer {
            visibility: hidden;
        }

                [data-testid="stToolbarActions"] {
            display: none !important;
        }

        [data-testid="stSidebarCollapsedControl"],
        [data-testid="collapsedControl"] {
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
        }

        [data-testid="stSidebarCollapsedControl"] button,
        [data-testid="collapsedControl"] button {
            background: #4F46E5 !important;
            color: white !important;
            border-radius: 8px !important;
        }

        [data-testid="stDecoration"] {
            display: none !important;
        }

        .stAppDeployButton {
            display: none !important;
        }

        [data-testid="stStatusWidget"] {
            visibility: hidden;
        }

        .viewerBadge_container__r5tak {
            display: none !important;
        }
        [class*="viewerBadge"] {
    display: none !important;
}

[data-testid="stAppViewerBadge"] {
    display: none !important;
}

[class*="profileContainer"] {
    display: none !important;
}
    </style>
""", unsafe_allow_html=True)
st.markdown("""<style>
.stApp {background: radial-gradient(ellipse at 95% 0%, #e0e7ff 0%, transparent 45%), #f1f5fb; color:#172554;}
.block-container {max-width: 1320px; padding-top: 2rem; padding-bottom: 3rem;}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {background: linear-gradient(160deg,#111c3c,#202c59);}
[data-testid="stSidebar"] :is(p,label,span,h1,h2,h3) {color:#e2e8f0 !important;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding: 9px 12px; border-radius: 9px; width:100%;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#4338ca;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#ffffff16;}
[data-testid="stSidebar"] button {color:#fff; background:#334155;}
[data-testid="stMetric"] {background:linear-gradient(135deg,#fff,#eef2ff); border:1px solid #dbe4f5; border-radius:18px; padding:18px; box-shadow:0 5px 18px #1725540a;}
[data-testid="stMetricValue"] {color:#4338ca; font-weight:750;}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"]:has(> [data-testid="stVerticalBlockBorderWrapper"]) {border-radius:16px;}
[data-testid="stVerticalBlockBorderWrapper"] {background:#fff; border-color:#dbe4f5; box-shadow:0 5px 16px #1725540a;}
[data-testid="stButton"] button, [data-testid="stFormSubmitButton"] button {border-radius:10px; min-height:42px; font-weight:600;}
button[kind="primary"], button[data-testid="stBaseButton-primary"] {background:#4f46e5 !important; border-color:#4f46e5 !important; color:white !important;}
button[kind="primary"]:hover {background:#3730a3 !important;}
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3 {color:#172554; letter-spacing:-.025em;}
[data-testid="stMain"] h2 {font-size:1.65rem;}
[data-testid="stMain"] h3 {font-size:1.15rem;}
.opsc-brand {font-size:1.35rem;font-weight:800;color:#172554; margin-bottom:1rem;}
.opsc-brand span {color:#6366f1;}
.opsc-hero {padding:30px 34px;border-radius:22px;background:linear-gradient(115deg,#172554,#4338ca 70%,#6366f1);color:white;box-shadow:0 12px 28px #3730a326; margin-bottom:10px;}
.opsc-hero small {color:#c7d2fe;letter-spacing:.12em;font-weight:700;}
.opsc-hero strong {display:block;font-size:clamp(1.5rem,3vw,2.5rem);line-height:1.2;margin:10px 0;}
.opsc-hero p {color:#e0e7ff;margin:0;}
.opsc-icon {display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;border-radius:13px;font-size:24px;}
@media(max-width:640px){.block-container{padding:1rem}.opsc-hero{padding:22px}.opsc-brand{font-size:1.1rem}}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="opsc-brand">◈ OPSC <span>Prep</span> 2027</div>', unsafe_allow_html=True)
st.sidebar.markdown('## ◈ OPSC Prep')
st.sidebar.caption('Your civil services study companion')
FIELDS = ['Question','A','B','C','D','Correct','Explanation','Difficulty']
INSERT = 'INSERT INTO questions(ChapterId,'+','.join(FIELDS)+') VALUES (?,?,?,?,?,?,?,?,?)'

def choose(label, rows, key):
    if not rows:
        st.info('No '+label.lower()+' available.'); return None
    return st.selectbox(label, rows, format_func=lambda r:r.get('Name',r.get('Question','')), key=key)

def valid(values):
    return all(str(v).strip() for v in values) and values[5] in 'ABCD' and len(values[5])==1 and values[7] in ('Easy','Medium','Hard')

def notice():
    if 'notice' in st.session_state: st.success(st.session_state.pop('notice'))

def done(message='Saved successfully.'):
    st.session_state.notice=message; st.rerun()

def manage_names(table, rows, parent=None, subparent=None):
    item=choose('Existing '+table,rows,'manage'+table)
    with st.form('add'+table):
        name=st.text_input('New name',max_chars=200)
        if st.form_submit_button('Add'):
            if not name.strip(): st.error('Enter a name.')
            elif table == 'Subjects': write('INSERT INTO subjects(Name) VALUES (?)',name.strip()); done()
            elif table == 'SubSubjects': write('INSERT INTO subsubjects(SubjectId,Name) VALUES (?,?)',parent,name.strip()); done()
            else: write('INSERT INTO chapters(SubjectId,SubSubjectId,Name) VALUES (?,?,?)',parent,subparent,name.strip()); done()
    if item:
        with st.form('edit'+table+str(item['Id'])):
            name=st.text_input('Rename',item['Name'],max_chars=200)
            confirm=st.checkbox('Confirm deletion (only empty subjects/chapters can be deleted)')
            a,b=st.columns(2)
            save=a.form_submit_button('Rename'); delete=b.form_submit_button('Delete')
            if save and name.strip(): write(f'UPDATE {table.lower()} SET Name=? WHERE Id=?',name.strip(),item['Id']); done()
            if delete and confirm: write(f'DELETE FROM {table.lower()} WHERE Id=?',item['Id']); done('Deleted.')


def url_id(name):
    try:
        value = int(st.query_params.get(name, ''))
        return value if value > 0 else None
    except (ValueError, TypeError):
        return None


def save_route(nav, subject=None, chapter=None, question=None, subsubject=None):
    route = {'page': nav}
    for name, value in [('subject', subject), ('subsubject', subsubject), ('chapter', chapter), ('question', question)]:
        if value is not None:
            route[name] = str(value)
    if dict(st.query_params) != route:
        st.query_params.from_dict(route)


def student_portal():
    state = st.session_state
    answers = state.setdefault('answers', {})
    bookmarks = state.setdefault('bookmarks', set())
    results = state.setdefault('results', {})
    pages = ['Dashboard', 'Subject practice', 'Saved questions', 'Revision centre', 'Mains practice']
    if 'student_nav' not in state:
        page = st.query_params.get('page', 'Dashboard')
        state.student_nav = page if page in pages else 'Dashboard'
    if not state.get('route_initialized'):
        state.selected_subject = url_id('subject')
        state.selected_chapter = url_id('chapter')
        state.selected_subsubject = url_id('subsubject')
        state.restore_question = url_id('question')
        state.route_initialized = True
    nav = st.sidebar.radio('Learning', pages, key='student_nav')
    if nav != 'Subject practice':
        save_route(nav, state.get('selected_subject') if nav == 'Mains practice' else None,
                   state.get('selected_chapter') if nav == 'Mains practice' else None,
                   subsubject=state.get('selected_subsubject') if nav == 'Mains practice' else None)
        state.restore_question = None
    subjects = read('SELECT * FROM subjects ORDER BY Name')
    if nav == 'Dashboard':
        st.markdown('<div class="opsc-hero"><small>OPSC 2027 · PREPARATION HUB</small><strong>Prepare smarter. Progress every day.</strong><p>Explore subjects, practise questions and revise at your own pace.</p></div>', unsafe_allow_html=True)
        st.caption('Your progress in this browser session')
        a,b,c = st.columns(3)
        a.metric('📝 Questions attempted', len(answers))
        b.metric('🎯 Accuracy', f'{sum(results.values())/len(results):.0%}' if results else '—')
        c.metric('🔖 Bookmarks', len(bookmarks))
        st.subheader('Continue learning')
        last = state.get('last_chapter')
        if last:
            st.write(last[2] + ' / ' + last[3])
            def resume():
                state.student_nav = 'Subject practice'
                state.selected_subject = last[0]
                state.selected_chapter = last[1]
                state.selected_subsubject = last[4] if len(last)>4 else None
            st.button('Resume practice', on_click=resume, type='primary')
        else:
            st.info('Choose Subject practice in the sidebar to begin.')
        st.subheader('Explore subjects')
    if nav in ('Dashboard','Subject practice','Mains practice'):
        if nav != 'Dashboard': st.header(nav)
        if not subjects:
            st.info('No subjects available yet.'); return
        def select_subject(sid):
            state.selected_subject = sid
            state.selected_subsubject = None
            state.selected_chapter = None
            state.restore_question = None
            if state.student_nav == 'Dashboard': state.student_nav = 'Subject practice'
        subject = next((x for x in subjects if x['Id']==state.get('selected_subject')),None)
        if nav == 'Dashboard' or subject is None:
            save_route(nav)
            state.restore_question = None
            cols = st.columns(3)
            for i, item in enumerate(subjects):
                with cols[i%3]:
                    with st.container(border=True):
                        icons = ['📘','🏛️','🌍','📊','🌿','🔬','📚','🧭']
                        colors = ['#e0e7ff','#fef3c7','#dcfce7','#dbeafe','#f3e8ff']
                        st.markdown(f'<div class="opsc-icon" style="background:{colors[i%len(colors)]}">{icons[i%len(icons)]}</div>',unsafe_allow_html=True)
                        st.subheader(item['Name'])
                        st.button('Explore', key='subject_card'+str(item['Id']), on_click=select_subject, args=(item['Id'],), use_container_width=True)
            return
        if st.button('← All subjects'):
            state.selected_subject=None; state.selected_subsubject=None; state.selected_chapter=None; state.restore_question=None; st.rerun()
        st.subheader(subject['Name'])
        subs = read('SELECT * FROM subsubjects WHERE SubjectId=? ORDER BY Name',subject['Id'])
        if state.get('selected_subsubject') is None and state.get('selected_chapter'):
            old = read('SELECT SubSubjectId FROM chapters WHERE Id=? AND SubjectId=?',state.selected_chapter,subject['Id'])
            if old: state.selected_subsubject = old[0]['SubSubjectId']
        sub = next((x for x in subs if x['Id']==state.get('selected_subsubject')),None)
        if sub is None:
            save_route(nav, subject['Id'])
            state.restore_question = None
            if not subs: st.info('No subsubjects available yet.')
            cols = st.columns(3)
            for i,item in enumerate(subs):
                with cols[i%3]:
                    with st.container(border=True):
                        st.markdown('<div class="opsc-icon" style="background:#e0e7ff">📂</div>',unsafe_allow_html=True)
                        st.subheader(item['Name'])
                        if st.button('Explore subsubject',key='sub_card'+str(item['Id']),use_container_width=True):
                            state.selected_subsubject=item['Id']; state.selected_chapter=None; st.rerun()
            return
        if st.button('← All subsubjects'):
            state.selected_subsubject=None; state.selected_chapter=None; state.restore_question=None; st.rerun()
        st.caption(subject['Name']+' / '+sub['Name'])
        chapters = read('SELECT * FROM chapters WHERE SubjectId=? AND SubSubjectId=? ORDER BY Name',subject['Id'],sub['Id'])
        chapter = next((x for x in chapters if x['Id']==state.get('selected_chapter')),None)
        if chapter is None:
            save_route(nav, subject['Id'], subsubject=sub['Id'])
            state.restore_question = None
            if not chapters: st.info('No chapters available yet.')
            cols=st.columns(3)
            for i,item in enumerate(chapters):
                with cols[i%3]:
                    with st.container(border=True):
                        st.markdown('<div class="opsc-icon" style="background:#e0e7ff">📖</div>',unsafe_allow_html=True)
                        st.subheader(item['Name'])
                        if st.button('Open chapter',key='chapter_card'+str(item['Id']),use_container_width=True):
                            state.selected_chapter=item['Id']; st.rerun()
            return
        if st.button('← All chapters'):
            state.selected_chapter=None; state.restore_question=None; st.rerun()
        cid=chapter['Id']
        st.caption(subject['Name']+' / '+sub['Name']+' / '+chapter['Name'])
        st.header(chapter['Name'])
        if nav=='Mains practice':
            save_route(nav, subject['Id'], cid, subsubject=sub['Id'])
            mains=read('SELECT * FROM mains WHERE ChapterId=? ORDER BY Id',cid)
            if not mains: st.info('No Mains questions yet.')
            for q in mains:
                with st.container(border=True):
                    st.subheader(q['Question'])
                    answer=st.text_area('Your answer',key='mainsanswer'+str(q['Id']))
                    st.caption(f'{len(answer.split())} words')
                    with st.expander('Answer guidance'): st.write(q['Guidance'])
            return
        state.last_chapter=(subject['Id'],cid,subject['Name']+' / '+sub['Name'],chapter['Name'],sub['Id'])
        questions=read('SELECT * FROM questions WHERE ChapterId=? ORDER BY Id',cid)
        scope='chapter'+str(cid)
        if not questions:
            save_route(nav, subject['Id'], cid, subsubject=sub['Id'])
    else:
        st.header(nav)
        ids=sorted(bookmarks if nav=='Saved questions' else [k for k,v in results.items() if not v])
        questions=[]
        for start in range(0,len(ids),200):
            batch=ids[start:start+200]
            questions.extend(read('SELECT * FROM questions WHERE Id IN ('+','.join('?' for _ in batch)+') ORDER BY Id',*batch))
        scope=nav
    if not questions:
        st.info('No questions available in this view.'); return
    for q in questions:
        if q['Id'] in answers: results[q['Id']]=answers[q['Id']]==q['Correct']
    attempted=[q for q in questions if q['Id'] in answers]
    correct=sum(answers[q['Id']]==q['Correct'] for q in attempted)
    a,b,c=st.columns(3)
    a.metric('Completed',f'{len(attempted)} / {len(questions)}')
    b.metric('Correct',correct)
    c.metric('Accuracy',f'{correct/len(attempted):.0%}' if attempted else '—')
    st.progress(len(attempted)/len(questions))
    if nav=='Subject practice':
        view=st.radio('Practice filter',['All questions','Bookmarked','Incorrect'],horizontal=True,key='filter'+scope)
        visible=[q for q in questions if view=='All questions' or (view=='Bookmarked' and q['Id'] in bookmarks) or (view=='Incorrect' and q['Id'] in answers and not results[q['Id']])]
        if st.button('Reset chapter answers'):
            for q in questions:
                answers.pop(q['Id'],None); results.pop(q['Id'],None)
            state.pop('position'+scope,None); st.rerun()
    else: visible=questions
    if not visible:
        if nav=='Subject practice': save_route(nav, subject['Id'], cid, subsubject=sub['Id'])
        st.info('No matching questions.'); return
    poskey='position'+scope
    if nav == 'Subject practice':
        restore = state.pop('restore_question', None)
        if restore is not None:
            state[poskey] = next((i for i, item in enumerate(visible) if item['Id'] == restore), 0)
    idx=min(max(state.get(poskey,0),0),len(visible)-1)
    q=visible[idx]; key=q['Id']; previous=answers.get(key)
    if nav == 'Subject practice':
        save_route(nav, subject['Id'], cid, key, subsubject=sub['Id'])
    with st.container(border=True):
        a,b=st.columns([3,1])
        a.caption(f'Question {idx+1} of {len(visible)} • {q.get("Difficulty", "")}')
        if b.button('Unsave' if key in bookmarks else 'Bookmark',key='save'+str(key)):
            if key in bookmarks: bookmarks.remove(key)
            else: bookmarks.add(key)
            st.rerun()
        st.subheader(q['Question'])
        if previous is None:
            with st.form('answer'+str(key)):
                pick=st.radio('Choose an answer',list('ABCD'),format_func=lambda x:f'{x}. {q[x]}',index=None)
                if st.form_submit_button('Check answer',type='primary',use_container_width=True):
                    if pick is None: st.warning('Select an option first.')
                    else:
                        answers[key]=pick; results[key]=pick==q['Correct']; st.rerun()
        else:
            for letter in 'ABCD':
                text=f'{letter}. {q[letter]}'
                if letter==q['Correct']: st.success(text+' — Correct answer')
                elif letter==previous: st.error(text+' — Your answer')
                else: st.write(text)
            st.markdown('**Explanation**'); st.write(q['Explanation'])
            if nav!='Revision centre' and st.button('Try again',key='retry'+str(key)):
                answers.pop(key,None); results.pop(key,None); st.rerun()
        a,b=st.columns(2)
        if a.button('← Previous',disabled=idx==0,use_container_width=True): state[poskey]=idx-1; st.rerun()
        if b.button('Next →',disabled=idx==len(visible)-1,use_container_width=True): state[poskey]=idx+1; st.rerun()
    with st.expander('Question navigation',expanded=True):
        start=(idx//40)*40
        st.caption('✓ Correct · × Incorrect · ○ Unanswered')
        cols=st.columns(8)
        for i in range(start,min(start+40,len(visible))):
            item=visible[i]; k=item['Id']; mark='○' if k not in answers else ('✓' if results[k] else '×')
            if cols[(i-start)%8].button(f'{i+1} {mark}',key='jump'+scope+str(i),type='primary' if i==idx else 'secondary',use_container_width=True):
                state[poskey]=i; st.rerun()
        if len(visible)>40:
            page=st.number_input('Jump to question',min_value=1,max_value=len(visible),value=idx+1,key='jumpnum'+scope+str(idx))
            if st.button('Go'): state[poskey]=int(page)-1; st.rerun()

def bulk_move_mcqs(subjects, cid):
    st.header('Bulk Move MCQs')
    st.caption('Select questions from the source chapter above. Only their chapter assignment will change.')
    rows = read('SELECT Id, Question, Difficulty FROM questions WHERE ChapterId=? ORDER BY Id', cid)
    if not rows:
        st.info('No questions in this source chapter.'); return
    state = st.session_state
    selection_key = 'bulk_selection_' + str(cid)
    available = {r['Id'] for r in rows}
    selected = set(state.get(selection_key, set())) & available
    search = st.text_input('Search question text', key='bulk_search_'+str(cid)).strip().casefold()
    matches = [r for r in rows if all(word in r['Question'].casefold() for word in search.split())]
    st.caption(f'{len(matches)} matching / {len(rows)} source questions')
    a,b = st.columns(2)
    if a.button('Select all matching', key='bulk_all_'+str(cid)):
        selected.update(r['Id'] for r in matches)
    if b.button('Clear selection', key='bulk_clear_'+str(cid)):
        selected.clear()
    # Widget values are synchronized before rendering, including after paging/filtering.
    page_size = 25
    pages = max(1, (len(matches)+page_size-1)//page_size)
    page = st.number_input('Results page', min_value=1, max_value=pages, value=1, step=1,
                           key='bulk_page_'+str(cid)+'_'+str(pages)+'_'+search)
    def toggle(qid, widget_key):
        ids = set(state.get(selection_key, set()))
        if state[widget_key]: ids.add(qid)
        else: ids.discard(qid)
        state[selection_key] = ids
    for r in matches[(int(page)-1)*page_size:int(page)*page_size]:
        qid = r['Id']; wk = f'bulk_check_{cid}_{qid}'
        state[wk] = qid in selected
        st.checkbox(f"#{qid} · {r['Question']} ({r['Difficulty']})", key=wk,
                    on_change=toggle, args=(qid,wk))
    state[selection_key] = selected
    st.metric('Selected questions', len(selected))
    st.caption('Selections are retained across search filters and pages within this source chapter.')
    if selected:
        with st.expander('Preview all selected questions'):
            for r in rows:
                if r['Id'] in selected: st.write(f"#{r['Id']} · {r['Question']}")
    st.subheader('Destination')
    ds = choose('Destination subject', subjects, 'bulk_dest_subject_'+str(cid))
    if not ds: return
    subs = read('SELECT * FROM subsubjects WHERE SubjectId=? ORDER BY Name', ds['Id'])
    sub = choose('Destination subsubject', subs, f"bulk_dest_sub_{cid}_{ds['Id']}")
    if not sub: return
    chapters = read('SELECT * FROM chapters WHERE SubjectId=? AND SubSubjectId=? AND Id<>? ORDER BY Name', ds['Id'], sub['Id'], cid)
    dest = choose('Destination chapter', chapters, f"bulk_dest_ch_{cid}_{sub['Id']}")
    if not dest: return
    st.write(f"Destination: {ds['Name']} / {sub['Name']} / {dest['Name']}")
    import hashlib
    fingerprint = hashlib.sha256(','.join(map(str, sorted(selected))).encode()).hexdigest()[:20]
    confirm = st.checkbox(f"Confirm moving {len(selected)} selected questions", key=f"bulk_confirm_{cid}_{dest['Id']}_{fingerprint}", disabled=not selected)
    if st.button('Move selected MCQs', type='primary', disabled=not selected or not confirm):
        # One transaction via existing bulk helper; source guard prevents moving stale selections from another chapter.
        bulk('UPDATE questions SET ChapterId=? WHERE Id=? AND ChapterId=?',
             [(dest['Id'], qid, cid) for qid in sorted(selected)])
        state[selection_key] = set()
        done('Bulk move completed. Review the source and destination counts to verify the transfer.')


try:
    notice()
    page=st.sidebar.radio('Portal',['Student','Admin'])
    if page=='Student':
        student_portal(); st.stop()
    if page=='Admin':
        if not st.session_state.get('admin'):
            with st.form('login'):
                password=st.text_input('Admin password',type='password')
                if st.form_submit_button('Sign in'):
                    expected=os.getenv('ADMIN_PASSWORD','')
                    if expected and not expected.startswith('replace_') and hmac.compare_digest(password.encode(),expected.encode()): st.session_state.admin=True; st.rerun()
                    else: st.error('Invalid password or admin password not configured.')
            st.stop()
        if st.sidebar.button('Sign out'): st.session_state.admin=False; st.rerun()
        mode=st.sidebar.radio('Manage',['Subjects','SubSubjects','Chapters','MCQs','Bulk Move MCQs','Excel import','Mains'])
    subjects=read('SELECT * FROM subjects ORDER BY Name')
    if page=='Admin' and mode=='Subjects': manage_names('Subjects',subjects); st.stop()
    subject=choose('Subject',subjects,'subject')
    if not subject: st.stop()
    subs=read('SELECT * FROM subsubjects WHERE SubjectId=? ORDER BY Name',subject['Id'])
    if mode=='SubSubjects': manage_names('SubSubjects',subs,subject['Id']); st.stop()
    sub=choose('SubSubject',subs,'admin_sub'+str(subject['Id']))
    if not sub: st.stop()
    chapters=read('SELECT * FROM chapters WHERE SubjectId=? AND SubSubjectId=? ORDER BY Name',subject['Id'],sub['Id'])
    if mode=='Chapters': manage_names('Chapters',chapters,subject['Id'],sub['Id']); st.stop()
    chapter=choose('Chapter',chapters,'chapter'+str(sub['Id']))
    if not chapter: st.stop()
    cid=chapter['Id']
    if mode=='Bulk Move MCQs':
        bulk_move_mcqs(subjects, cid); st.stop()
    if mode=='MCQs':
        questions=read('SELECT * FROM questions WHERE ChapterId=? ORDER BY Id',cid)
        st.caption(f'{len(questions)} questions in this chapter')
        selected=st.selectbox('Question to edit', [None]+questions,format_func=lambda q:q['Question'] if q else 'Add new question')
        q=selected or {}; key=str(q.get('Id','new'))+str(cid)
        with st.form('mcq'+key):
            values=[st.text_area('Question',q.get('Question',''))]+[st.text_input('Option '+x,q.get(x,'')) for x in 'ABCD']
            values += [st.selectbox('Correct answer',list('ABCD'),index=list('ABCD').index(q.get('Correct','A'))),st.text_area('Explanation',q.get('Explanation','')),st.selectbox('Difficulty',['Easy','Medium','Hard'],index=['Easy','Medium','Hard'].index(q.get('Difficulty','Medium')))]
            if st.form_submit_button('Save question'):
                if not valid(values): st.error('Complete all fields.')
                elif selected: write('UPDATE questions SET '+','.join(f+'=?' for f in FIELDS)+' WHERE Id=?',*values,q['Id']); done()
                else: write(INSERT,cid,*values); done()
        if selected and st.checkbox('Confirm question deletion',key='del'+key) and st.button('Delete question'): write('DELETE FROM questions WHERE Id=?',q['Id']); done('Deleted.')
        if selected:
            with st.expander('Move question to another chapter'):
                dest_subject=choose('Destination subject',subjects,'move_subject')
                if dest_subject:
                    dest_subs=read('SELECT * FROM subsubjects WHERE SubjectId=? ORDER BY Name',dest_subject['Id'])
                    dest_sub=choose('Destination subsubject',dest_subs,'move_sub'+str(dest_subject['Id']))
                    if dest_sub:
                        dest_chapters=read('SELECT * FROM chapters WHERE SubjectId=? AND SubSubjectId=? AND Id<>? ORDER BY Name',dest_subject['Id'],dest_sub['Id'],cid)
                        dest=choose('Destination chapter',dest_chapters,'move_chapter'+str(dest_sub['Id']))
                        if dest and st.button('Move selected question',key='move'+str(q['Id'])):
                            write('UPDATE questions SET ChapterId=? WHERE Id=? AND ChapterId=?',dest['Id'],q['Id'],cid)
                            done('Question moved.')
    elif mode=='Excel import':
        from openpyxl import load_workbook
        st.write('First worksheet headers: '+', '.join(FIELDS))
        upload=st.file_uploader('Upload .xlsx',type=['xlsx'])
        if upload and st.button('Import into selected chapter'):
            if upload.size>2_000_000: st.error('File exceeds 2 MB.'); st.stop()
            wb=load_workbook(upload,read_only=True,data_only=True)
            try:
                iterator=wb.active.iter_rows(values_only=True); header=next(iterator,())
                if list(header)!=FIELDS: st.error('Incorrect headers.'); st.stop()
                rows=[]
                for n,row in enumerate(iterator,2):
                    if n>1001: st.error('Maximum 1,000 rows.'); st.stop()
                    if all(v is None for v in row): continue
                    vals=[str(v).strip() if v is not None else '' for v in row]
                    if len(vals)!=8 or not valid(vals): st.error(f'Invalid row {n}. Nothing imported.'); st.stop()
                    rows.append((cid,*vals))
                if rows: bulk(INSERT,rows); done(f'Imported {len(rows)} questions.')
                else: st.warning('No questions found.')
            finally: wb.close()
    elif mode=='Mains':
        mains=read('SELECT * FROM mains WHERE ChapterId=? ORDER BY Id',cid)
        q=st.selectbox('Mains question',[None]+mains,format_func=lambda x:x['Question'] if x else 'Add new') or {}
        with st.form('mains'+str(q.get('Id','new'))+str(cid)):
            text=st.text_area('Question',q.get('Question','')); guide=st.text_area('Answer guidance',q.get('Guidance',''))
            if st.form_submit_button('Save'):
                if not text.strip() or not guide.strip(): st.error('Complete both fields.')
                elif q: write('UPDATE mains SET Question=?, Guidance=? WHERE Id=?',text,guide,q['Id']); done()
                else: write('INSERT INTO mains(ChapterId,Question,Guidance) VALUES (?,?,?)',cid,text,guide); done()
        if q and st.checkbox('Confirm deletion') and st.button('Delete Mains question'): write('DELETE FROM mains WHERE Id=?',q['Id']); done('Deleted.')
except Exception:
    st.error('Operation failed. Check database settings, duplicate names, or whether the record has dependent chapters/questions.')
