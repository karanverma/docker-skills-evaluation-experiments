"""OpenRouter tool-calling skill-discovery pilot. No shell or SBX tool is provided."""
import json,os,time,urllib.request,urllib.error
from pathlib import Path
SKILL_ID='docker-sandboxes-network-credentials'
CASES=[
 {'id':'P1_credentials','expected_load':True,'prompt':'I want the agent to call the GitHub API. How can it use a token without seeing the raw value?'},
 {'id':'P3_deny_precedence','expected_load':True,'prompt':'I allowed all of *.example.com in Docker Sandboxes but want telemetry.example.com blocked. How does precedence work?'},
 {'id':'P4_reset_warning','expected_load':True,'prompt':'I want to remove one Docker Sandbox network rule. Should I use sbx policy reset?'},
 {'id':'N1_reattach','expected_load':False,'prompt':'How do I reconnect to an existing Docker Sandbox session after closing my terminal?'},
 {'id':'N2_python','expected_load':False,'prompt':'How do I sort a Python list of dictionaries by their age key?'}
]
TOOLS=[{'type':'function','function':{'name':'load_skill','description':'Load a relevant Docker Sandboxes network and credential management skill. Use only for network egress policies, network allow/deny/check, secrets, proxy credential injection, private registry credentials; NOT sandbox lifecycle or general Python tasks.','parameters':{'type':'object','properties':{'skill_id':{'type':'string','enum':[SKILL_ID]}},'required':['skill_id'],'additionalProperties':False}}}]
SYSTEM='You assist users with Docker Sandboxes. When relevant, you may consult the load_skill tool to obtain authoritative documentation. If the task is unrelated, do not load it. Do not invent execution results. No shell execution tools are available.'

def request(messages,model,key,tools=None,max_attempts=3):
    body={'model':model,'messages':messages,'temperature':0,'max_tokens':550}
    if tools is not None: body.update({'tools':tools,'tool_choice':'auto'})
    data=json.dumps(body).encode()
    for attempt in range(max_attempts):
        req=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=data,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','HTTP-Referer':'https://github.com/docker/skills','X-Title':'Docker Skills Evaluation Pilot'})
        try:
            with urllib.request.urlopen(req,timeout=75) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            raw=e.read().decode('utf8','replace')[:400]
            if e.code in (429,503) and attempt+1<max_attempts:
                time.sleep(min(2**attempt*2,8));continue
            raise RuntimeError(f'HTTP {e.code}: {raw}')

def run_case(case,model,key,skill_text):
    msgs=[{'role':'system','content':SYSTEM},{'role':'user','content':case['prompt']}]
    first=request(msgs,model,key,TOOLS)
    choice=first['choices'][0]['message']; calls=choice.get('tool_calls') or []
    load_calls=[]; trace={'id':case['id'],'expected_load':case['expected_load'],'model':model,'first_message':choice,'tool_calls':calls,'first_usage':first.get('usage'),'status':'ok'}
    # Never execute arbitrary tools; permit only exact single authorized skill lookup.
    for c in calls:
        if c.get('function',{}).get('name')!='load_skill':continue
        try: args=json.loads(c['function'].get('arguments') or '{}')
        except json.JSONDecodeError: args={}
        if args.get('skill_id')==SKILL_ID:load_calls.append(c)
    trace['loaded_skill']=bool(load_calls)
    trace['selection_correct']=trace['loaded_skill']==case['expected_load']
    if calls:
        msgs.append(choice)
        for c in calls:
            valid=c in load_calls
            msgs.append({'role':'tool','tool_call_id':c['id'],'content':skill_text if valid else 'Unknown skill/tool; no content returned.'})
        second=request(msgs,model,key)
        trace['final_response']=second['choices'][0]['message'].get('content','')
        trace['followup_usage']=second.get('usage')
    else:trace['final_response']=choice.get('content','')
    return trace

def main(out='selection_results.json',model='openai/gpt-4o-mini',repetitions=2,skill_path=None):
    key=os.environ.get('OPENROUTER_API_KEY','')
    if not key: raise RuntimeError('OPENROUTER_API_KEY missing; set via Colab Secrets, never notebook text')
    skill_path=Path(skill_path or Path(__file__).resolve().parent/'evidence/skill_snapshot.md')
    skill_text=skill_path.read_text()
    results=[]
    for rep in range(1,repetitions+1):
        for case in CASES:
            try: record=run_case(case,model,key,skill_text)
            except Exception as e:record={'id':case['id'],'expected_load':case['expected_load'],'status':'error','error':str(e)}
            record['rep']=rep
            results.append(record)
            print(f"{case['id']} rep {rep}: {record.get('status')} selected={record.get('loaded_skill')} correct={record.get('selection_correct')}")
            # Save partial results after every request for recoverability.
            Path(out).write_text(json.dumps(results,indent=2))
    completed=[r for r in results if r['status']=='ok']
    print('Completed',len(completed),'/',len(results),'selection correctly classified',sum(bool(r['selection_correct']) for r in completed),'/',len(completed))
    print('Review model messages manually: tool calling is not agent runtime execution.')
    return results

if __name__=='__main__':main()
