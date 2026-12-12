"""Coverage of actual inputs and independent, non-notifying HT card tracking."""
import datetime as dt
import unittest
import test_decision_v5 as D
import test_goal_periods_live as H
import live_v4 as V


class Coverage(unittest.TestCase):
    setUp=D.DeskTests.setUp
    tearDown=D.DeskTests.tearDown
    bundle=D.DeskTests.bundle

    def check(self):
        V.dispatch(self.c,{'action':'radar_telegram','enabled':False,'card_leagues':['Test']},self.before)
        V.import_bundle(self.c,'packball',self.bundle('packball'),self.before)
        exported=V.export_analysis(self.c,self.before)
        self.assertTrue(exported['matches'][0]['cards_selected'])
        self.assertEqual(exported['analyst_prompt'],'V6')
        self.assertEqual(exported['schema'],'stratedge.research.v4')
        return V.import_bundle(self.c,'analyst',self.bundle('analyst'),self.before)['coverage']['checks'][0]

    def test_missing_visitor_blocks_both_sides_not_goals(self):
        self.ctx['teams']['a']['card_references']=None
        row=self.check()
        self.assertTrue(row['cards']['h']['yellow_series'])
        self.assertFalse(row['cards']['a']['yellow_series'])
        self.assertFalse(any(v['ready'] for v in row['cards'].values()))
        self.assertTrue(row['referee_ready'])
        self.assertEqual(row['goals']['HT'],{'h':'ready','a':'ready'})

    def test_only_own_fouls_required_and_periods_not_inverted(self):
        a=self.ctx['teams']['a']
        a['card_references']['away']['fouls_for_per_match']=None
        a['goal_halves']['away']['first_half']['conceded_per_match']=.799
        a['goal_halves']['away']['second_half']['scored_per_match']=None
        row=self.check()
        self.assertTrue(row['cards']['h']['ready'])
        self.assertFalse(row['cards']['a']['ready'])
        self.assertEqual(row['goals'],{'HT':{'h':'below','a':'ready'},'2H':{'a':'missing','h':'ready'}})
        self.assertFalse(row['started'])

    def test_appointment_not_upgraded_and_no_profile_substitution(self):
        self.ctx['referee']['appointment']='reported'
        self.m['prematch']['sot_a']=None
        row=self.check()
        self.assertFalse(row['referee_ready'])
        self.assertFalse(row['cards']['a']['ready'])
        self.assertEqual(row['goals']['HT']['a'],'missing')
        self.assertEqual(row['goals']['HT']['h'],'ready')

    def test_score_state_and_quality_never_impute_unknown(self):
        r=dict(self.r,minute=70,score={'h':1,'a':2})
        d=dict(team='a',market='goals',status='neutral')
        def features():
            return V.prospective_research(r,d,None,None,self.now)['features']
        self.assertEqual(features()['remaining_regulation_minutes'],20)
        self.assertEqual(features()['score_state'],'leading')
        self.assertIsNone(features()['inside_share_10m'])
        d['shot_quality']={'windows':{'10':{'shots':dict(value=4,usable=True),'shots_inside':dict(value=0,usable=True)}}}
        self.assertEqual(features()['inside_share_10m'],0)
        d['shot_quality']['windows']['10']['shots_inside']['usable']=False
        self.assertIsNone(features()['inside_share_10m'])


class ParallelYellow(unittest.TestCase):
    setUp=H.HalfResults.setUp
    tearDown=H.HalfResults.tearDown
    bundle=H.HalfResults.bundle
    prepare=H.HalfResults.prepare
    add=H.HalfResults.add
    emit=H.HalfResults.emit
    reading=H.HalfResults.reading
    advance=H.HalfResults.advance
    twice=H.HalfResults.twice
    result=H.HalfResults.result

    def study(self):
        return V.card_half_status(self.c,self.event['id'])

    def test_stoppage_then_half_and_second_period_do_not_double_count(self):
        t=self.emit('cards')
        self.assertEqual(t['period'],'FT')
        self.assertIsNone(self.study()['data']['target']['quote'])
        self.now+=dt.timedelta(minutes=10)
        self.r.update(minute=45,minute_extra=3)
        self.twice(market='cards')
        self.assertEqual(self.study()['outcome'],'pending')
        self.twice(market='cards',state='HT')
        self.assertEqual(self.study()['outcome'],'not_observed')
        self.send.assert_not_called()
        self.now+=dt.timedelta(minutes=22)
        self.r.update(minute=52,minute_extra=0)
        self.twice(market='cards',value=1)
        self.assertEqual(self.result()['outcome'],'observed')
        self.assertEqual(self.study()['outcome'],'not_observed')
        self.send.assert_called_once()
        day=self.now.date().isoformat()
        x=V.export_daily_review(self.c,day,self.now)['learning']
        self.assertEqual(x['breakdown']['alert_count'],1)
        proof=x['result_proofs']
        self.assertEqual(proof['card_half_study']['counts']['not_observed'],1)
        for sid in self.study()['data']['evidence']['confirmed_samples']:
            self.assertIn(str(sid),proof['samples'])
        history=V.daily_history(self.c,{'day':day},self.now)
        self.assertEqual(history['items'][0]['card_half_study']['outcome'],'not_observed')

    def test_half_retraction_and_reconfirmation(self):
        self.emit('cards')
        self.now+=dt.timedelta(minutes=10)
        self.r.update(minute=45,minute_extra=1)
        self.twice(market='cards',value=1)
        self.twice(market='cards',value=0)
        self.twice(market='cards',value=1,state='HT')
        self.assertEqual([x['outcome'] for x in self.study()['data']['revisions']],
                         ['pending','observed','pending','observed'])
        self.assertEqual(self.send.call_count,3)  # Only FT messages.

    def test_missing_pause_does_not_use_second_half(self):
        self.emit('cards')
        self.now+=dt.timedelta(minutes=35)
        self.r['minute']=55
        self.twice(market='cards',value=1)
        self.now+=dt.timedelta(hours=7)
        V.settle_radar_results(self.c,self.now)
        self.assertEqual(self.result()['outcome'],'observed')
        self.assertEqual(self.study()['outcome'],'unknown')

    def test_one_extra_and_exact_cutoff(self):
        r=dict(self.r,minute=44)
        r['stats']['yellow_cards']['a']=1
        d={'market':'cards','team':'a','observed':1}
        self.assertEqual(V.card_half_target(r,d,self.now+dt.timedelta(seconds=59))['line'],1.5)
        self.assertIsNone(V.card_half_target(r,d,self.now+dt.timedelta(seconds=60)))
        self.assertIsNone(V.card_half_target(dict(r,minute=46),d,self.now))
