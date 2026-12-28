import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Main {
    record Node(String id, boolean ingress, boolean endpoint, long volume) {}
    record Link(String from, String to) {}
    record Network(List<Node> nodes, List<Link> links) {}

    static String id(String value) {
        if (!value.matches("[A-Za-z0-9][A-Za-z0-9_-]{0,47}"))
            throw new IllegalArgumentException("invalid id: " + value);
        return value;
    }
    static boolean flag(String value) {
        if (!value.equals("0") && !value.equals("1"))
            throw new IllegalArgumentException("invalid flag: " + value);
        return value.equals("1");
    }
    static long volume(String value) {
        if (!value.matches("[0-9]+")) throw new IllegalArgumentException("invalid volume");
        long result = Long.parseLong(value);
        if (result > 1_000_000_000_000L) throw new IllegalArgumentException("volume out of range");
        return result;
    }
    static Network load(Reader reader) throws IOException {
        var nodes = new LinkedHashMap<String, Node>();
        var links = new LinkedHashSet<Link>();
        var input = new BufferedReader(reader);
        String line;
        int number = 0;
        while ((line = input.readLine()) != null) {
            number++;
            if (line.isBlank()) continue;
            String[] fields = line.strip().split("\\s+");
            try {
                if (fields[0].equals("N") && fields.length == 5) {
                    var node = new Node(id(fields[1]), flag(fields[2]), flag(fields[3]), volume(fields[4]));
                    if (!node.endpoint() && node.volume() != 0)
                        throw new IllegalArgumentException("non-endpoint volume");
                    var old = nodes.putIfAbsent(node.id(), node);
                    if (old != null && !old.equals(node)) throw new IllegalArgumentException("conflicting node");
                } else if (fields[0].equals("L") && fields.length == 3) {
                    links.add(new Link(id(fields[1]), id(fields[2])));
                } else throw new IllegalArgumentException("invalid record");
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("line " + number + ": " + ex.getMessage(), ex);
            }
        }
        for (var link : links) {
            if (!nodes.containsKey(link.from()) || !nodes.containsKey(link.to()))
                throw new IllegalArgumentException("unknown link endpoint: " + link);
        }
        return new Network(List.copyOf(nodes.values()), List.copyOf(links));
    }

    static List<String> report(Network network) {
        return List.of("not_implemented");
    }

    public static void main(String[] args) {
        if (args.length < 1 || args.length > 2 || (args.length == 2 && !args[1].equals("--validate"))) {
            System.err.println("usage: java Main <network.txt> [--validate]");
            System.exit(2);
        }
        try (var reader = Files.newBufferedReader(Path.of(args[0]))) {
            Network network = load(reader);
            if (args.length == 2) {
                System.out.printf("nodes=%d links=%d%n", network.nodes().size(), network.links().size());
            } else {
                for (String line : report(network)) System.out.println(line);
            }
        } catch (IOException | IllegalArgumentException ex) {
            System.err.println(ex.getMessage());
            System.exit(1);
        }
    }
}
