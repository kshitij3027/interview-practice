require_relative 'snapshot'
require_relative 'report'

if $PROGRAM_NAME == __FILE__
  begin
    args = ARGV.dup
    validate = args.first == '--validate'
    args.shift if validate
    raise InvalidSnapshot, 'usage: ruby cli.rb [--validate] snapshot.json' unless args.size == 1
    snapshot = Snapshot.load(JSON.parse(File.read(args[0])))
    result = validate ? snapshot.transform_values(&:size) : report(snapshot)
    puts JSON.generate(result)
  rescue InvalidSnapshot, JSON::ParserError, SystemCallError => e
    warn e.message
    exit 1
  end
end
