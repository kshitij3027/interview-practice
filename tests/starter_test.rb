require 'minitest/autorun'
require 'tempfile'
require 'stringio'
require_relative '../grantbridge'

class StarterTest < Minitest::Test
  FIXTURE = File.expand_path('../fixtures/programs.json', __dir__)

  def with_data(data)
    Tempfile.create('grantbridge') do |file|
      file.write(JSON.generate(data))
      file.flush
      yield file.path
    end
  end

  def test_load_preserves_programs_and_namespaces
    p = GrantBridge.load_programs(FIXTURE)
    assert_equal %w[north south empty large], p.map { |x| x[:id] }
    assert_equal 8, p[0][:funds]['F1']
    assert_equal 5, p[1][:funds]['F1']
    assert_equal 9, p[0][:offers].size
  end

  def test_conflicting_duplicate_rejected
    data = JSON.parse(File.read(FIXTURE))
    data[0]['offers'] << { 'fund'=>'F1', 'request'=>'B', 'cap'=>1, 'fee'=>1 }
    with_data(data) { |path| assert_raises(ArgumentError) { GrantBridge.load_programs(path) } }
  end

  def test_unknown_reference_rejected
    data = JSON.parse(File.read(FIXTURE))
    data[0]['offers'][0]['request'] = 'missing'
    with_data(data) { |path| assert_raises(ArgumentError) { GrantBridge.load_programs(path) } }
  end

  def test_validate_cli
    out, err = StringIO.new, StringIO.new
    assert_equal 0, GrantBridge.run(['--validate', FIXTURE], out: out, err: err)
    assert_equal({ 'programs'=>4, 'offers'=>14 }, JSON.parse(out.string))
    assert_empty err.string
  end
end
