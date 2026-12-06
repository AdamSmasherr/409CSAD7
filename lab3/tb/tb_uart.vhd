library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.env.all;

-- Self-checking testbench; serial source/decoder are independent of RTL FSMs.
entity tb_uart is end entity;
architecture sim of tb_uart is
  constant CLK_PERIOD : time := 83.333334 ns; -- 12 MHz to time resolution.
  constant N : positive := 104;
  constant BIT_TIME : time := CLK_PERIOD*N;
  signal clk : std_logic := '0';
  signal reset : std_logic := '1';
  signal tx_start, tx_busy, tx_done, txd : std_logic := '0';
  signal tx_data, rx_data : std_logic_vector(7 downto 0) := (others => '0');
  signal serial_in : std_logic := '1';
  signal loopback : boolean := true;
  signal rxd, rx_valid, rx_error, rx_busy : std_logic;
  signal received, errors, completed : natural := 0;
  signal last_data : std_logic_vector(7 downto 0) := (others => '0');
begin
  clk <= not clk after CLK_PERIOD/2;
  rxd <= txd when loopback else serial_in;
  dut : entity work.uart_top generic map (CLKS_PER_BIT => N)
    port map (clk, reset, tx_start, tx_data, txd, tx_busy, tx_done,
              rxd, rx_data, rx_valid, rx_error, rx_busy);

  monitor : process
    variable prev_valid, prev_error, prev_done : std_logic := '0';
  begin
    wait until rising_edge(clk);
    wait for 1 ns; -- Observe outputs after registered/delta updates.
    assert not (rx_valid = '1' and rx_error = '1')
      report "valid and error overlap" severity failure;
    assert not (rx_valid = '1' and prev_valid = '1')
      report "valid wider than one clock" severity failure;
    assert not (rx_error = '1' and prev_error = '1')
      report "error wider than one clock" severity failure;
    assert not (tx_done = '1' and prev_done = '1')
      report "done wider than one clock" severity failure;
    if rx_valid = '1' then
      received <= received + 1;
      last_data <= rx_data;
    end if;
    if rx_error = '1' then errors <= errors + 1; end if;
    if tx_done = '1' then completed <= completed + 1; end if;
    prev_valid := rx_valid;
    prev_error := rx_error;
    prev_done := tx_done;
  end process;

  stimulus : process
    -- Send a complete external frame, including optional malformed stop.
    procedure send_rx(value : natural; period : time := BIT_TIME;
                      stop_value : std_logic := '1') is
      variable bits : std_logic_vector(7 downto 0);
    begin
      bits := std_logic_vector(to_unsigned(value, 8));
      serial_in <= '0'; wait for period;
      for i in 0 to 7 loop
        serial_in <= bits(i); wait for period;
      end loop;
      serial_in <= stop_value; wait for period;
    end procedure;

    procedure expect_rx(value : natural; old_count : natural) is
    begin
      wait for 6*CLK_PERIOD;
      assert received = old_count+1
        report "Rx event count mismatch for " & integer'image(value)
        severity failure;
      assert last_data = std_logic_vector(to_unsigned(value, 8))
        report "Rx payload mismatch for " & integer'image(value)
        severity failure;
    end procedure;

    -- Decode every transmitted bit independently and check loopback result.
    procedure check_tx(value : natural; inject_busy : boolean := false) is
      variable bits : std_logic_vector(7 downto 0);
      variable old_rx, old_done : natural;
      variable t_start : time;
    begin
      old_rx := received; old_done := completed;
      bits := std_logic_vector(to_unsigned(value, 8));
      wait until falling_edge(clk);
      tx_data <= bits; tx_start <= '1';
      wait until falling_edge(txd) for 2*CLK_PERIOD;
      assert txd = '0' report "Tx did not start" severity failure;
      t_start := now;
      wait until falling_edge(clk);
      tx_start <= '0'; tx_data <= not bits;
      wait for BIT_TIME/2 - (now-t_start);
      assert txd = '0' and tx_busy = '1'
        report "Invalid start bit or busy" severity failure;
      if inject_busy then tx_start <= '1'; end if;
      for i in 0 to 7 loop
        wait for BIT_TIME;
        assert txd = bits(i)
          report "Tx bit order/data mismatch" severity failure;
        tx_start <= '0';
      end loop;
      wait for BIT_TIME;
      assert txd = '1' and tx_busy = '1'
        report "Invalid stop bit" severity failure;
      -- Completion must occur exactly after 10 full bit periods.
      wait until tx_done = '1' for BIT_TIME;
      assert tx_done = '1' and now-t_start = 10*BIT_TIME
        report "Tx frame duration mismatch" severity failure;
      wait for 6*CLK_PERIOD;
      assert completed = old_done+1 and tx_busy = '0'
        report "Tx completion mismatch" severity failure;
      assert received = old_rx+1 and last_data = bits
        report "Loopback mismatch" severity failure;
    end procedure;
    variable before_rx, before_error, before_done : natural;
  begin
    wait for 6*CLK_PERIOD;
    wait until falling_edge(clk); reset <= '0';
    wait for 4*CLK_PERIOD;
    assert txd = '1' and tx_busy = '0' and rx_busy = '0'
      report "Reset/idle state mismatch" severity failure;
    report "TEST reset/idle PASS";

    for value in 0 to 255 loop
      check_tx(value, value = 165);
    end loop;
    assert errors = 0 report "Unexpected loopback error" severity failure;
    report "TEST exhaustive Tx decoder + Rx loopback: 256/256 PASS";
    report "TEST busy request ignored and input data latched PASS";

    loopback <= false; wait for 2*BIT_TIME + 17 ns;
    -- Consecutive frames have no extra idle gap, with different payloads.
    before_rx := received;
    send_rx(150); send_rx(60);
    expect_rx(60, before_rx+1);
    report "TEST independent asynchronous Rx, adjacent frames PASS";

    before_rx := received;
    wait for 19 ns; send_rx(85, BIT_TIME*98/100);
    expect_rx(85, before_rx);
    before_rx := received;
    wait for BIT_TIME + 31 ns; send_rx(170, BIT_TIME*102/100);
    expect_rx(170, before_rx);
    report "TEST external bit periods -2% and +2% PASS";

    before_rx := received; before_error := errors;
    serial_in <= '0'; wait for BIT_TIME/4;
    serial_in <= '1'; wait for 2*BIT_TIME;
    assert received = before_rx and errors = before_error
      report "False start accepted" severity failure;
    report "TEST false start rejected PASS";

    send_rx(0, BIT_TIME, '0');
    wait for 12*BIT_TIME; -- Hold a break after the bad stop.
    assert errors = before_error+1 and received = before_rx
      report "Framing error/break handling mismatch" severity failure;
    serial_in <= '1'; wait for 2*BIT_TIME;
    send_rx(195); expect_rx(195, before_rx);
    report "TEST bad stop, held-low break, recovery PASS";

    -- Reset aborts simultaneous active Tx/Rx without completion events.
    before_rx := received; before_error := errors;
    before_done := completed;
    wait until falling_edge(clk);
    tx_start <= '1'; tx_data <= x"A7"; serial_in <= '0';
    wait until falling_edge(clk); tx_start <= '0';
    wait for 3*BIT_TIME;
    wait until falling_edge(clk); reset <= '1'; serial_in <= '1';
    wait for 4*CLK_PERIOD;
    assert txd = '1' and tx_busy = '0' and rx_busy = '0'
      report "Reset did not abort frames" severity failure;
    wait until falling_edge(clk); reset <= '0';
    wait for 12*BIT_TIME;
    assert received = before_rx and errors = before_error
      and completed = before_done
      report "Aborted frame produced an event" severity failure;
    send_rx(231); expect_rx(231, before_rx);
    loopback <= true; wait for 2*BIT_TIME; check_tx(90);
    report "TEST reset during simultaneous Tx/Rx and restart PASS";
    report "SUMMARY received=" & integer'image(received) &
      " completed=" & integer'image(completed) &
      " expected_errors=" & integer'image(errors);
    report "ALL TESTS PASSED";
    stop;
    wait;
  end process;

  watchdog : process
  begin
    wait for 40 ms;
    assert false report "Testbench timeout" severity failure;
  end process;
end architecture;
