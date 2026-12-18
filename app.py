"""Optional local dashboard; run with streamlit run app.py."""
import json

import streamlit as st

from groundcheck import check_grounding

st.set_page_config(page_title='GroundCheck AI', layout='wide')
st.title('GroundCheck AI')
st.caption('Local, deterministic claim verification — not a semantic entailment model.')
left, right = st.columns(2)
reference = left.text_area('Reference document', 'The plan costs $20.', height=220)
answer = right.text_area('AI-generated answer', 'The plan costs $20. The plan includes insurance.', height=220)
if st.button('Check grounding', type='primary'):
    st.session_state['result'] = check_grounding(reference, answer)
    st.session_state['inputs'] = (reference, answer)
if st.session_state.get('inputs') == (reference, answer):
    result = st.session_state['result']
    st.metric('Grounding score', f'{result.grounding_score:g}%' if result.grounding_score is not None else 'N/A')
    for col, (verdict, count) in zip(st.columns(4), result.summary.items()):
        col.metric(verdict, count)
    for row in result.claims:
        with st.container(border=True):
            st.write(row.verdict, '—', row.claim)
            st.write(row.explanation)
            with st.expander('Relevant evidence'):
                for evidence in row.evidence:
                    st.text(evidence)
    st.download_button('Export JSON', json.dumps(result.to_dict(), indent=2), 'grounding.json', 'application/json')
