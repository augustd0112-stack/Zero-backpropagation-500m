"""Unscored demonstrations of both frozen models. Store each actual reply."""
from v8_freeze import verify, OUT
from v8_eval import save
from v5_engine import Dialogue

DEMOS = {
    'Corrections across topics':[
        'Dana lives in Oslo.', 'Milo lives in Lisbon.', 'Where does Dana live?',
        'What about Milo?', 'Actually he lives in Vienna now.', 'Where does Milo live?',
        'Where did Milo live before?', 'Where does Dana live?'],
    'Project steps':[
        'My tasks are edit, record and publish.',
        'Record before edit.', 'Publish after edit.', 'What is next?', 'Done.',
        'What should I do next?', 'Undo that.', 'What is next?'],
    'Reasoning with new predicates':[
        'All glens are dorps. All dorps are pells. Mina is a glen.',
        'Is Mina a pell?', 'Is Mina a lurp?', 'Mina is not a pell.', 'Is there a contradiction?'],
    'Revising a calculation':[
        '23 * 8', 'Use 10 instead of 8.', 'Divide that by 5 then add 12.', 'Undo that.'],
    'Word forms':[
        'What is the past tense of fly?', 'And its past participle?', 'What is the opposite of narrow?'],
    'Connecting facts':[
        'What is the capital of Norway?', 'Which continent is it on?', 'What about Peru?'],
    'Working on a goal':[
        'I want to learn drawing because I like comics.', 'I only have 20 minutes.', 'Where should I start?', 'What should I do next?'],
    'Casual conversation':[
        'I tried recording thunder last night.', 'The recording mostly caught wind.', 'How could I make it clearer?'],
}

def main():
    lock=verify()
    results={}
    lines=['# Unedited example conversations','',
        'These probes illustrate supported turns and failures. Each section starts a new session. The inputs were written for demonstration and are excluded from the benchmark scores.','']
    for profile in ('v7-500m','v8-500m'):
        net=Dialogue('models/'+profile+'.npz')
        results[profile]={}
        for title,turns in DEMOS.items():
            net.reset()
            records=[]
            for message in turns:
                reply=net.reply(message)
                records.append(dict(message=message,reply=reply,readout=net.last_reasoning))
            results[profile][title]=records
        del net
    save('dialogues',results)
    def cell(text):return text.replace('|','&#124;').replace('\n','<br>')
    for name,messages in DEMOS.items():
        lines.extend(['## '+name,'','| You | V7 | V8 |','|---|---|---|'])
        for i,m in enumerate(messages):
            fields=[m]+[results[k][name][i]['reply'] for k in results]
            lines.append('| '+' | '.join(map(cell,fields))+' |')
        lines.append('')
    (OUT/'DIALOGUES.md').write_text('\n'.join(lines),encoding='utf8')
if __name__=='__main__':main()
