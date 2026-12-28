import java.io.StringReader;

public class StarterTest {
    static Main.Network load(String text) throws Exception {
        return Main.load(new StringReader(text));
    }
    static void invalid(String text) throws Exception {
        try { load(text); } catch (IllegalArgumentException expected) { return; }
        throw new AssertionError("expected invalid snapshot: " + text);
    }
    public static void main(String[] args) throws Exception {
        var network = load("L A B\nN B 0 1 0\nN A 1 0 0\nN A 1 0 0\nL A B\nL B B\n");
        assert network.nodes().size() == 2;
        assert network.links().size() == 2;
        assert network.nodes().get(0).endpoint();
        assert network.nodes().get(0).volume() == 0;
        assert load("\n").nodes().isEmpty();
        invalid("N A 0 0 0\nN A 1 0 0\n");
        invalid("N A 1 0 0\nL A B\n");
        invalid("N A 1 0 5\n");
        invalid("N A true 0 0\n");
        invalid("N A 0 1 1000000000001\n");
        invalid("N - 1 0 0\n");
        System.out.println("starter: 11 checks passed");
    }
}
