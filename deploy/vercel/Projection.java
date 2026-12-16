import java.io.*;
import java.nio.file.Path;
import java.util.*;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.neo4j.dbms.api.*;
import org.neo4j.graphdb.*;
import org.neo4j.configuration.GraphDatabaseSettings;

// One temporary database per worker. Every request is rolled back before replying.
public class Projection {
    static final ObjectMapper json = new ObjectMapper();
    static Map<String,Object> project(GraphDatabaseService db, Map<String,Object> data) {
        try (Transaction tx = db.beginTx()) {
            tx.execute("UNWIND $assets AS a CREATE (n:BatteryTraceAsset) SET n = a", data).close();
            tx.execute("UNWIND $links AS l MATCH (a:BatteryTraceAsset {asset_code:l.parent_code}), (b:BatteryTraceAsset {asset_code:l.child_code}) CREATE (a)-[r:BT_RELATED]->(b) SET r = l",data).close();
            Map<String,Object> result = new HashMap<>(tx.execute(
                "MATCH (n:BatteryTraceAsset) OPTIONAL MATCH (n)-[r:BT_RELATED]->() RETURN count(DISTINCT n) AS synced_assets, count(r) AS synced_relationships").next());
            int limit = Math.min(20,Math.max(1, (int)data.get("depth")));
            String edges = "[:BT_RELATED*1.." + limit + "]";
            String pattern = "up".equals(data.get("direction")) ? "<-"+edges+"-" : "-"+edges+"->";
            var paths = new ArrayList<Map<String,Object>>();
            if (!data.get("code").equals("")) {
                try (Result rows = tx.execute("MATCH p=(:BatteryTraceAsset {asset_code:$code})"+pattern+
                    "(:BatteryTraceAsset) RETURN [n IN nodes(p) | n.asset_code] AS path, [n IN nodes(p) | n.asset_type] AS types, length(p) AS depth ORDER BY depth,path",data)) {
                    rows.forEachRemaining(paths::add);
                }
            }
            result.put("paths",paths);
            result.put("database","Neo4j Community "+org.neo4j.kernel.internal.Version.getNeo4jVersion());
            result.put("asset_code",data.get("code"));
            result.put("direction",data.get("direction"));
            tx.rollback();
            return result;
        }
    }
    public static void main(String[] args) throws Exception {
        var manager = new DatabaseManagementServiceBuilder(Path.of(args[0]))
            .setConfig(GraphDatabaseSettings.pagecache_memory, 33554432L)
            .setConfig(GraphDatabaseSettings.preallocate_logical_logs,false)
            .build();
        var db = manager.database("neo4j");
        try (var reader = new BufferedReader(new InputStreamReader(System.in))) {
            for(String line; (line=reader.readLine())!=null;) {
                try {
                    var response = project(db,json.readValue(line,Map.class));
                    System.out.println("BT:"+json.writeValueAsString(response));
                } catch(Exception ex) {
                    System.err.println(ex.getClass().getName());
                    System.out.println("BT:null");
                }
            }
        } finally { manager.shutdown(); }
    }
}
