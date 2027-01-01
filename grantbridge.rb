require 'json'

module GrantBridge
  ID = /\A[A-Za-z0-9_-]{1,40}\z/
  LIMIT = 1_000_000_000
  module_function

  def ensure_valid(condition, message)
    raise ArgumentError, message unless condition
  end

  def identifier(value)
    ensure_valid(value.is_a?(String) && ID.match?(value), 'invalid id')
    value
  end

  def amount(value)
    ensure_valid(value.is_a?(Integer) && value.between?(0, LIMIT), 'invalid amount')
    value
  end

  def records(value, limit)
    ensure_valid(value.is_a?(Array) && value.length <= limit, 'invalid collection')
    ensure_valid(value.all? { |row| row.is_a?(Hash) }, 'invalid record')
    value
  end

  def load_programs(path)
    programs = records(JSON.parse(File.read(path)), 20)
    seen = {}
    programs.map do |p|
      id = identifier(p['id'])
      ensure_valid(!seen[id], 'duplicate program')
      seen[id] = true
      funds = {}
      requests = {}
      offers = {}
      records(p['funds'], 120).each do |f|
        key = identifier(f['id'])
        ensure_valid(!funds.key?(key), 'duplicate fund')
        funds[key] = amount(f['balance'])
      end
      records(p['requests'], 150).each do |r|
        key = identifier(r['id'])
        ensure_valid(!requests.key?(key), 'duplicate request')
        ensure_valid([true, false].include?(r['urgent']), 'invalid urgency')
        requests[key] = { demand: amount(r['demand']), urgent: r['urgent'] }
      end
      records(p['offers'], 2000).each do |o|
        f = identifier(o['fund'])
        r = identifier(o['request'])
        ensure_valid(funds.key?(f) && requests.key?(r), 'unknown offer endpoint')
        key = [f, r]
        value = { cap: amount(o['cap']), fee: amount(o['fee']) }
        ensure_valid(!offers.key?(key) || offers[key] == value, 'conflicting offer')
        offers[key] = value
      end
      { id: id, funds: funds, requests: requests, offers: offers }
    end
  end

  def allocate(program)
    raise NotImplementedError, 'allocation report not implemented'
  end

  def run(args, out: $stdout, err: $stderr)
    validate = args.first == '--validate'
    paths = validate ? args.drop(1) : args
    raise ArgumentError, 'usage: ruby grantbridge.rb [--validate] FILE' unless paths.length == 1
    programs = load_programs(paths.first)
    if validate
      out.puts JSON.generate({ programs: programs.size, offers: programs.sum { |p| p[:offers].size } })
    else
      out.puts JSON.generate(programs.map { |p| allocate(p) })
    end
    0
  rescue NotImplementedError => e
    err.puts e.message
    2
  rescue ArgumentError, JSON::ParserError, SystemCallError => e
    err.puts e.message
    1
  end
end

exit GrantBridge.run(ARGV) if $PROGRAM_NAME == __FILE__
