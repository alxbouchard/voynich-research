"""Known-answer toy checks before generating any fresh literary controls."""
import model


def rows_for(tails, mapping, repeat=2):
    rows=[]
    for s, ts in tails.items():
        for tail in ts:
            for k in range(repeat):
                for initial,w in [(True,s+tail),(False,mapping[s]+tail)]:
                    rows.append({'id':str(len(rows)),'word':list(w),'initial':initial,'last':False})
    return rows


def main():
    tails={'x':['foo','bar','gee','hij'],'y':['klm','nop','qrs','tuv'],'z':['wxy','abc','def','ghi']}
    expected={'x':'a','y':'b','z':'c'}
    rows=rows_for(tails,expected)
    m=model.fit(rows);a=model.witness(m,rows)
    assert m['candidate_map']==expected and a['authorized_map']==expected
    extra=rows_for({'x':['jkl']},{'x':'d'},repeat=1)
    assert model.witness(m,rows+extra)['authorized_map']==expected
    shifted=rows_for(tails,{'x':'d','y':'e','z':'f'})
    assert not model.witness(m,shifted)['authorized']
    split=rows+rows_for({'q':tails['x']},{'q':'a'})
    assert model.fit(split)['split_source_evidence']
    assert not model.witness(m,split)['authorized']
    pp=model.predict(a,[{'id':'held-out','word':list('xzzzz'),'initial':True,'last':False},
                        {'id':'unknown','word':list('qzzzz'),'initial':True,'last':False}])
    assert pp[0]['normalized']==list('azzzz') and pp[1]['normalized'] is None
    print('Toy checks passed: exact map, isolated collision, changed mapping, repeated split, unseen-tail transfer, abstention.')


if __name__=='__main__':main()
