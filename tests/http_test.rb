require 'minitest/autorun'
require 'net/http'
require_relative '../server'

class HttpTest < Minitest::Test
  def setup
    @app = App.new(port: 0)
    @thread = Thread.new { @app.start }
  end
  def teardown
    @app.stop
    @thread.join
  end
  def get(path)
    Net::HTTP.get_response(URI("http://127.0.0.1:#{@app.port}#{path}"))
  end
  def post(path, body)
    Net::HTTP.post(URI("http://127.0.0.1:#{@app.port}#{path}"), body, 'Content-Type' => 'application/json')
  end
  def test_inventory_and_assets
    assert_equal 200, get('/').code.to_i
    assert_includes get('/app.mjs').body, 'api.inventory'
    assert_equal 2, JSON.parse(get('/api/labs').body).length
    assert_equal %w[S01 S02], JSON.parse(get('/api/inventory?lab=north&q=shared').body).map { |s| s['id'] }
    assert_equal 404, get('/api/inventory?lab=missing').code.to_i
  end
  def test_note_and_conflict
    path = '/api/note?lab=north'
    payload = JSON.generate(id: 'S01', revision: 3, note: 'Changed')
    assert_equal 4, JSON.parse(post(path, payload).body)['revision']
    assert_equal 409, post(path, payload).code.to_i
    assert_equal 400, post(path, '{').code.to_i
    assert_equal 'Changed', JSON.parse(get('/api/inventory?lab=north').body).first['note']
  end
end
