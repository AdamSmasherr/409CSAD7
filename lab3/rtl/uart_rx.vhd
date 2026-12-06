library ieee;
use ieee.std_logic_1164.all;

-- UART 8N1 receiver with independent bit timer and start validation.
entity uart_rx is
  generic (CLKS_PER_BIT : positive := 104);
  port (
    clk, reset : in std_logic; -- Synchronous active-high reset.
    rxd : in std_logic;        -- Asynchronous external serial input.
    data_out : out std_logic_vector(7 downto 0);
    valid, frame_error, busy : out std_logic
  );
end entity;

architecture rtl of uart_rx is
  type state_t is (IDLE, START_BIT, DATA_BITS, STOP_BIT, RECOVER);
  signal state : state_t := IDLE;
  signal rx_meta, rx_sync : std_logic := '1';
  attribute ASYNC_REG : string;
  attribute ASYNC_REG of rx_meta, rx_sync : signal is "TRUE";
  signal count : natural range 0 to CLKS_PER_BIT-1 := 0;
  signal bit_index : natural range 0 to 7 := 0;
  signal payload : std_logic_vector(7 downto 0) := (others => '0');
begin
  assert CLKS_PER_BIT >= 4 report "CLKS_PER_BIT must be >= 4" severity failure;
  busy <= '0' when state = IDLE else '1';

  process(clk)
  begin
    if rising_edge(clk) then
      -- The state machine reads only the second synchronization stage.
      rx_meta <= rxd;
      rx_sync <= rx_meta;
      valid <= '0';
      frame_error <= '0';
      if reset = '1' then
        rx_meta <= '1';
        rx_sync <= '1';
        state <= IDLE;
        count <= 0;
        bit_index <= 0;
        payload <= (others => '0');
        data_out <= (others => '0');
      else
        case state is
          when IDLE =>
            if rx_sync = '0' then
              count <= CLKS_PER_BIT/2-1;
              state <= START_BIT;
            end if;
          when START_BIT =>
            if count /= 0 then
              count <= count - 1;
            elsif rx_sync = '0' then
              count <= CLKS_PER_BIT-1;
              bit_index <= 0;
              state <= DATA_BITS;
            else
              state <= IDLE; -- Short low pulse is a false start.
            end if;
          when DATA_BITS =>
            if count /= 0 then
              count <= count - 1;
            else
              payload(bit_index) <= rx_sync;
              count <= CLKS_PER_BIT-1;
              if bit_index = 7 then
                state <= STOP_BIT;
              else
                bit_index <= bit_index + 1;
              end if;
            end if;
          when STOP_BIT =>
            if count /= 0 then
              count <= count - 1;
            elsif rx_sync = '1' then
              data_out <= payload;
              valid <= '1';
              state <= IDLE;
            else
              frame_error <= '1';
              state <= RECOVER; -- A held-low break must not create frames.
            end if;
          when RECOVER =>
            if rx_sync = '1' then
              state <= IDLE;
            end if;
        end case;
      end if;
    end if;
  end process;
end architecture;
