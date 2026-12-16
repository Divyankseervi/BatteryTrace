"""Projection contracts. Live database verification is a separate opt-in run."""
from unittest.mock import patch
from harness import DbCase, ServerCase
import neo4j_graph as graph


class GraphRoutes(ServerCase):
    def test_bad_depth(self):
        self.assertEqual(self.get('/api/neo4j/lineage/PACK-1001?max_depth=oops')[0], 400)

    def test_service_role_cannot_sync(self):
        self.assertEqual(self.post('/api/neo4j/sync', {})[0], 403)


class GraphProjection(DbCase):
    @patch.object(graph, 'PASSWORD', '')
    def test_disabled_graph(self):
        self.assertFalse(graph.status()['available'])
        with self.assertRaises(graph.DomainError) as err:
            graph.sync(self.con)
        self.assertEqual(err.exception.status, 503)

    @patch.object(graph, 'PASSWORD', 'fixture')
    @patch.object(graph, '_request', side_effect=OSError('private diagnostic'))
    def test_status_checks_database_and_hides_details(self, request):
        result = graph.status()
        self.assertFalse(result['available'])
        self.assertNotIn('private diagnostic', str(result))
        self.assertEqual(request.call_args.args[0], graph._tx_url())

    @patch.object(graph, 'PASSWORD', 'fixture')
    @patch.object(graph, '_run', return_value=[])
    def test_scoped_projection_and_path_direction(self, run):
        graph.sync(self.con)
        statement = run.call_args.args[0][0]['statement']
        self.assertIn('(:BatteryTraceAsset)-[r:BT_RELATED]->(:BatteryTraceAsset)', statement)
        for direction, pattern in [('up', '<-[:BT_RELATED*1..8]-('), ('down', '-[:BT_RELATED*1..8]->(')]:
            graph.lineage('PACK-1001', direction)
            self.assertIn(pattern, run.call_args.args[0][0]['statement'])
