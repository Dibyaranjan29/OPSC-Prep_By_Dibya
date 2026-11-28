import os, hmac
import streamlit as st
from openpyxl import load_workbook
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

        [data-testid="stToolbar"] {
            display: none !important;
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
st.title('OPSC Prep 2027')
st.caption('Chapter-wise practice • Prelims & Mains')
FIELDS = ['Question','A','B','C','D','Correct','Explanation','Difficulty']
INSERT = 'INSERT INTO Questions(ChapterId,'+','.join(FIELDS)+') VALUES (?,?,?,?,?,?,?,?,?)'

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

def manage_names(table, rows, parent=None):
    item=choose('Existing '+table,rows,'manage'+table)
    with st.form('add'+table):
        name=st.text_input('New name',max_chars=200)
        if st.form_submit_button('Add'):
            if not name.strip(): st.error('Enter a name.')
            elif parent is None: write('INSERT INTO Subjects(Name) VALUES (?)',name.strip()); done()
            else: write('INSERT INTO Chapters(SubjectId,Name) VALUES (?,?)',parent,name.strip()); done()
    if item:
        with st.form('edit'+table+str(item['Id'])):
            name=st.text_input('Rename',item['Name'],max_chars=200)
            confirm=st.checkbox('Confirm deletion (only empty subjects/chapters can be deleted)')
            a,b=st.columns(2)
            save=a.form_submit_button('Rename'); delete=b.form_submit_button('Delete')
            if save and name.strip(): write(f'UPDATE {table} SET Name=? WHERE Id=?',name.strip(),item['Id']); done()
            if delete and confirm: write(f'DELETE FROM {table} WHERE Id=?',item['Id']); done('Deleted.')

try:
    notice()
    page=st.sidebar.radio('Portal',['Student','Admin'])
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
        mode=st.sidebar.radio('Manage',['Subjects','Chapters','MCQs','Excel import','Mains'])
    subjects=read('SELECT * FROM Subjects ORDER BY Name')
    if page=='Admin' and mode=='Subjects': manage_names('Subjects',subjects); st.stop()
    subject=choose('Subject',subjects,'subject')
    if not subject: st.stop()
    chapters=read('SELECT * FROM Chapters WHERE SubjectId=? ORDER BY Name',subject['Id'])
    if page=='Admin' and mode=='Chapters': manage_names('Chapters',chapters,subject['Id']); st.stop()
    chapter=choose('Chapter',chapters,'chapter'+str(subject['Id']))
    if not chapter: st.stop()
    cid=chapter['Id']
    questions=read('SELECT * FROM Questions WHERE ChapterId=? ORDER BY Id',cid)
    mains=read('SELECT * FROM Mains WHERE ChapterId=? ORDER BY Id',cid)
    if page=='Student':
        tab=st.radio('Practice',['Prelims MCQs','Mains'],horizontal=True)
        if tab=='Prelims MCQs':
            answers=st.session_state.setdefault('answers',{})
            current=[q for q in questions if q['Id'] in answers]
            correct = sum(answers[q['Id']]==q['Correct'] for q in current)
            a,b=st.columns(2)
            a.metric('Score',f'{correct} / {len(current)}')
            b.metric('Accuracy',f'{correct/len(current):.0%}' if current else '—')
            bookmarks=st.session_state.setdefault('bookmarks',set())
            view=st.radio('Show',['All questions','Bookmarked','Incorrect'],horizontal=True)
            visible=[q for q in questions if view=='All questions' or (view=='Bookmarked' and q['Id'] in bookmarks) or (view=='Incorrect' and q['Id'] in answers and answers[q['Id']]!=q['Correct'])]
            if st.button('Reset chapter practice'):
                for q in questions: answers.pop(q['Id'],None); st.session_state.pop('pick'+str(q['Id']),None)
                st.rerun()
            if not questions: st.info('No MCQs yet.')
            for i,q in enumerate(visible,1):
                st.subheader(f"{i}. {q['Question']}")
                key=q['Id']; previous=answers.get(key)
                if st.button('Remove bookmark' if key in bookmarks else 'Bookmark',key='bookmark'+str(key)):
                    if key in bookmarks: bookmarks.remove(key)
                    else: bookmarks.add(key)
                    st.rerun()
                pick=st.radio('Choose answer',list('ABCD'),format_func=lambda x:f'{x}. {q[x]}',index=None if previous is None else list('ABCD').index(previous),key='pick'+str(key),disabled=previous is not None)
                if previous is None and st.button('Check answer',key='check'+str(key),disabled=pick is None): answers[key]=pick; st.rerun()
                if previous is not None:
                    if previous==q['Correct']: st.success('Correct!')
                    else: st.error('Correct answer: '+q['Correct']+'. '+q[q['Correct']])
                    st.write(q['Explanation'])
                st.divider()
        else:
            if not mains: st.info('No Mains questions yet.')
            for q in mains:
                st.subheader(q['Question']); answer=st.text_area('Your answer',key='mainsanswer'+str(q['Id'])); st.caption(f'{len(answer.split())} words')
                with st.expander('Answer guidance'): st.write(q['Guidance'])
    elif mode=='MCQs':
        st.caption(f'{len(questions)} questions in this chapter')
        selected=st.selectbox('Question to edit', [None]+questions,format_func=lambda q:q['Question'] if q else 'Add new question')
        q=selected or {}; key=str(q.get('Id','new'))+str(cid)
        with st.form('mcq'+key):
            values=[st.text_area('Question',q.get('Question',''))]+[st.text_input('Option '+x,q.get(x,'')) for x in 'ABCD']
            values += [st.selectbox('Correct answer',list('ABCD'),index=list('ABCD').index(q.get('Correct','A'))),st.text_area('Explanation',q.get('Explanation','')),st.selectbox('Difficulty',['Easy','Medium','Hard'],index=['Easy','Medium','Hard'].index(q.get('Difficulty','Medium')))]
            if st.form_submit_button('Save question'):
                if not valid(values): st.error('Complete all fields.')
                elif selected: write('UPDATE Questions SET '+','.join(f+'=?' for f in FIELDS)+' WHERE Id=?',*values,q['Id']); done()
                else: write(INSERT,cid,*values); done()
        if selected and st.checkbox('Confirm question deletion',key='del'+key) and st.button('Delete question'): write('DELETE FROM Questions WHERE Id=?',q['Id']); done('Deleted.')
    elif mode=='Excel import':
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
        q=st.selectbox('Mains question',[None]+mains,format_func=lambda x:x['Question'] if x else 'Add new') or {}
        with st.form('mains'+str(q.get('Id','new'))+str(cid)):
            text=st.text_area('Question',q.get('Question','')); guide=st.text_area('Answer guidance',q.get('Guidance',''))
            if st.form_submit_button('Save'):
                if not text.strip() or not guide.strip(): st.error('Complete both fields.')
                elif q: write('UPDATE Mains SET Question=?, Guidance=? WHERE Id=?',text,guide,q['Id']); done()
                else: write('INSERT INTO Mains(ChapterId,Question,Guidance) VALUES (?,?,?)',cid,text,guide); done()
        if q and st.checkbox('Confirm deletion') and st.button('Delete Mains question'): write('DELETE FROM Mains WHERE Id=?',q['Id']); done('Deleted.')
except Exception:
    st.error('Operation failed. Check database settings, duplicate names, or whether the record has dependent chapters/questions.')
