import unittest
import pandas as pd
from gerar_dados import gerar_dados, REFERENCIA
from analise import classificar,mensal

class TesteProjeto(unittest.TestCase):
    def setUp(self):
        self.d,self.t = gerar_dados()
    def test_integridade(self):
        self.assertEqual(len(self.d),200)
        self.assertTrue(self.d.id_doador.is_unique)
        self.assertTrue(self.t.id_doacao.is_unique)
        self.assertTrue(self.t.id_doador.isin(self.d.id_doador).all())
        self.assertTrue((self.t.valor>0).all())
        self.assertTrue((pd.to_datetime(self.t.data_doacao)<=REFERENCIA).all())
    def test_classificacao(self):
        p = classificar(self.d,self.t)
        self.assertEqual(len(p),200)
        self.assertTrue(p.pontuacao.between(0,6).all())
        self.assertTrue((p.loc[p.status=='Inativo','dias_sem_doar']>=90).all())
        self.assertTrue((p.loc[p.status=='Ativo','dias_sem_doar']<90).all())
        self.assertTrue((p.loc[p.prioridade=='Alta','status']=='Inativo').all())
        self.assertTrue((p.loc[p.prioridade=='Alta','pontuacao']>=5).all())
    def test_total(self):
        m=mensal(self.t,pd.Timestamp('2024-12-01'),REFERENCIA)
        self.assertEqual(len(m),24)
        self.assertAlmostEqual(m.valor.sum(),self.t.valor.sum())
    def test_reprodutibilidade(self):
        d,t=gerar_dados()
        pd.testing.assert_frame_equal(self.d,d)
        pd.testing.assert_frame_equal(self.t,t)
    def test_filtro_vazio(self):
        m=mensal(self.t.iloc[:0],pd.Timestamp('2026-11-01'),REFERENCIA)
        self.assertEqual(m.valor.sum(),0)

if __name__=='__main__':
    unittest.main()
