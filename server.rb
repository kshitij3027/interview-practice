require 'webrick'
require_relative 'store'
require_relative 'domain'

class App
  def initialize(store = Store.new, port: 8080)
    @inventory = Inventory.new(store)
    @server = WEBrick::HTTPServer.new(Port: port, BindAddress: '127.0.0.1', AccessLog: [], MimeTypes: WEBrick::HTTPUtils::DefaultMimeTypes.merge('mjs' => 'text/javascript'), Logger: WEBrick::Log.new($stderr, WEBrick::Log::WARN))
    @server.mount('/', WEBrick::HTTPServlet::FileHandler, File.join(__dir__, 'public'))
    @server.mount_proc('/api') { |req, res| route(req, res) }
  end
  def port = @server.config[:Port]
  def start = @server.start
  def stop = @server.shutdown

  def route(req, res)
    res['Content-Type'] = 'application/json; charset=utf-8'
    params = WEBrick::HTTPUtils.parse_query(req.query_string.to_s)
    lab = params['lab']
    data = case [req.request_method, req.path]
    when ['GET', '/api/labs'] then @inventory.labs
    when ['GET', '/api/inventory'] then @inventory.list(lab, params.fetch('q', ''))
    when ['POST', '/api/note']
      body = JSON.parse(req.body.to_s)
      raise DomainError.new(400, 'Expected an object') unless body.is_a?(Hash)
      @inventory.note(lab, body['id'], body['revision'], body['note'])
    else raise DomainError.new(404, 'Route not found')
    end
    res.body = JSON.generate(data)
  rescue JSON::ParserError
    res.status = 400
    res.body = JSON.generate(error: 'Invalid JSON')
  rescue DomainError => e
    res.status = e.status
    res.body = JSON.generate(error: e.message)
  end
end

if $PROGRAM_NAME == __FILE__
  app = App.new(port: Integer(ENV.fetch('PORT', '8080')))
  trap('INT') { app.stop }
  trap('TERM') { app.stop }
  puts "RelayBench at http://127.0.0.1:#{app.port}"
  app.start
end
