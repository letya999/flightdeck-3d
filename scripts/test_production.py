"""Numerical, authoring and camera boundaries. Run directly with Python."""
import copy,math,unittest
from production import *

class Production(unittest.TestCase):
    def setUp(self):
        self.m={'name':'Successful','source':'synthetic','period':'Q1 Q2','definition':'ok/all','labels':['A','B'],'values':[1.2,.15],'unit':'%','digits':2}
        self.d={'lang':'ru','production':{},'metrics':{'rate':self.m},'beats':[{'shot':{'view':'hero'},'title':'{{rate.delta}}','notes':'{{rate.relative}}'}]}
    def test_ambient(self):
        self.d['production']['ambient']=True
        prepare(copy.deepcopy(self.d),None)
        self.d['production']['ambient']='false'
        with self.assertRaisesRegex(ValueError,'ambient'):prepare(self.d,None)
    def test_warm_next(self):
        self.d['production']['preload']=True
        prepare(copy.deepcopy(self.d),None)
        self.d['production']['preload']=1
        with self.assertRaisesRegex(ValueError,'preload'):prepare(self.d,None)
    def test_camera_bank(self):
        for key in LIB['views']:
            v=pose(dict(view=key,at=[3,1,2],shift=[.3,-.5]))
            self.assertAlmostEqual(math.dist(v[0:3],v[3:6]),LIB['views'][key][2])
        self.assertEqual(len(LIB['views']),24)
    def test_bad_pose(self):
        for patch in ({'distance':0},{'el':90},{'az':'90'},{'roll':math.inf},{'targt':[3]},{'view':'missing'}):
            with self.assertRaises(ValueError):pose({'view':'front'}|patch)
    def test_points_vs_percent(self):
        prepare(self.d,None);b=self.d['beats'][0]
        self.assertEqual(b['title'],'−1,05\xa0п. п.');self.assertEqual(b['notes'],'−87,50%')
        self.assertIn('synthetic',b['source'])
    def test_relative_zero(self):
        self.m['values'][0]=0
        with self.assertRaisesRegex(ValueError,'positive baseline'):prepare(self.d,None)
    def test_sum_rates(self):
        with self.assertRaisesRegex(ValueError,'sum'):fmt(self.m,'sum',False)
    def test_csv(self):
        m={k:v for k,v in self.m.items() if k not in ('labels','values')}
        m['csv']='local.csv'
        metric(m,lambda _:'label,value\nApril,41\nMay,56\n')
        self.assertEqual(m['values'],[41,56])
        self.assertNotIn('csv',m)
    def test_invalid_data(self):
        for props in [{'labels':['A','A']},{'labels':[]},{'values':[1,101]},{'values':[1,math.nan]},{'definition':''},{'digits':-1}]:
            with self.assertRaises(ValueError):metric(self.m|props,None)
    def test_invalid_chart(self):
        for c in [dict(kind='ring'),dict(kind='split'),dict(kind='dot',limit=1),dict(kind='bars',reveal=3),dict(kind='line',box=[99,800,690,310])]:
            with self.assertRaises(ValueError):chart(dict(metric='rate',**c),self.d['metrics'])
        self.m['values'].reverse()
        with self.assertRaises(ValueError):chart(dict(metric='rate',kind='funnel'),self.d['metrics'])
    def test_threshold(self):
        self.m['threshold']=1.5
        self.d['beats'][0].update(chart=dict(metric='rate',kind='bars',limit=2),title='{{rate.threshold}}')
        prepare(self.d,None)
        self.assertEqual(self.d['beats'][0]['title'],'1,50%')
        self.assertEqual(self.d['beats'][0]['chart']['threshold'],1.5)
        with self.assertRaisesRegex(ValueError,'conflicting'):chart(dict(kind='bars',metric='rate',threshold=.7),self.d['metrics'])
    def test_bad_token(self):
        self.d['beats'][0]['title']='{{rate.unknown}}'
        with self.assertRaises(ValueError):prepare(self.d,None)
    def test_themes(self):
        for key in LIB['palettes']:
            for light in LIB['lights']:
                d=copy.deepcopy(self.d);d['production'].update(palette=key,light=light)
                prepare(d,None)
                self.assertEqual(set(d['production']['tokens']),set(ROLES))
    def test_story(self):
        self.d['story']={'decision':'no context'}
        with self.assertRaisesRegex(ValueError,'because'):prepare(self.d,None)
    def test_rig_validation(self):
        for props in [{'quality':'ultra'},{'palette':'bad'},{'colors':{'ink':'red'}},{'light':'sunny'}]:
            d=copy.deepcopy(self.d);d['production'].update(props)
            with self.assertRaises(ValueError):prepare(d,None)
if __name__=='__main__':unittest.main()
