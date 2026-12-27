-- Plays a command list in the original on a 48K Spectrum in MAME. Each time the
-- game waits for a command, it writes the state to UU_LOG. run.py starts it.
local out = assert(io.open(os.getenv("UU_LOG"), "w"))
local cmds = {}
for l in io.lines(os.getenv("UU_CMDS")) do cmds[#cmds + 1] = l end
local m = manager.machine
local mem = m.devices[":maincpu"].spaces["program"]

local rows = { [0] = {"CAPS","Z","X","C","V"}, {"A","S","D","F","G"}, {"Q","W","E","R","T"},
    {"1","2","3","4","5"}, {"0","9","8","7","6"}, {"P","O","I","U","Y"}, {"ENTER","L","K","J","H"},
    {" ","SYM","M","N","B"} }
local keys = {}
for r = 0, 7 do
    for b = 0, 4 do keys[rows[r][b + 1]] = m.ioport.ports[":LINE" .. r]:field(1 << b) end
end
local symbols = { ["*"] = "B", ["?"] = "C", ["!"] = "1", ["-"] = "J" }

local held = {}
local function down(...)
    for _, k in ipairs {...} do keys[k]:set_value(1); held[#held + 1] = k end
end
local function up()
    for _, k in ipairs(held) do keys[k]:clear_value() end
    held = {}
end
local function wait(n) for _ = 1, n do coroutine.yield() end end
local function line() return mem:read_u16(23621) end       -- PPC, the BASIC line
local function hex(a, n)
    local t = {}
    for i = 0, n - 1 do t[#t + 1] = string.format("%02x", mem:read_u8(a + i)) end
    return table.concat(t)
end
-- Each scroll clears row 23 last. By then the new line is in row 20.
local lines, clearing = {}, false
line_tap = mem:install_write_tap(0x50e0, 0x50e0, "lines", function()
    if clearing then return end
    clearing = true
    local t = {}
    for y = 0, 7 do t[#t + 1] = hex(0x5080 + y * 256, 32) end
    lines[#lines + 1] = table.concat(t)
    clearing = false
end)
local function dump(tag)
    out:write("CMD ", tag, "\nSEED ", mem:read_u16(23670), "\nVARS ", hex(49055, 53),
        "\nROOM ", hex(65522, 13), "\nSCR ", hex(16384, 6144), "\nLINES ", table.concat(lines, " "), "\n")
    lines = {}
    out:flush()
end

-- Waits for the input line, or for "another go". Returns false for the second.
local function idle()
    local n = 0
    while n < 6 do
        coroutine.yield()
        if line() == 7810 then n = n + 1
        elseif line() == 720 then return false
        else n = 0 end
    end
    return true
end
local function key(c)
    if symbols[c] then down("SYM", symbols[c]) else down(c) end
    local t = 0
    repeat
        coroutine.yield()
        t = t + 1
    until line() == 7870 or (c == "ENTER" and (line() < 7800 or line() > 7890)) or t > 200
    up()
    if c ~= "ENTER" then
        t = 0
        repeat coroutine.yield(); t = t + 1 until line() ~= 7870 or t > 200
    end
end
local function put_pos(at)
    for i = mem:read_u16(23627), mem:read_u16(23641) do    -- the variable pos
        if mem:read_u8(i) == 0xb0 and mem:read_u8(i + 1) == 0x6f and mem:read_u8(i + 2) == 0xf3 then
            for n, v in ipairs { 0, 0, at, 0, 0 } do mem:write_u8(i + 2 + n, v) end
            return
        end
    end
    error("no variable pos")
end

local co = coroutine.create(function()
    wait(150)
    down("J"); wait(8); up(); wait(8)
    for _ = 1, 2 do down("SYM", "P"); wait(8); up(); wait(8) end
    down("ENTER"); wait(8); up()
    for _, c in pairs(m.cassettes) do c:play() end
    while not (line() == 9998 and mem:read_u8(48960) == 0x3e and mem:read_u8(65278) == 0xc5
        and mem:read_u8(65532) == 0x80 and mem:read_u8(65534) == 0x0a) do wait(1) end
    while line() == 9998 do down("A"); wait(10); up(); wait(10) end
    while line() ~= 65 do wait(1) end
    wait(30)
    while line() == 65 do down("A"); wait(6); up(); wait(6) end
    idle()
    dump("(start)")
    for _, c in ipairs(cmds) do
        -- "=n v" gives flag n the value v
        local n, v = c:match("^=(%d+) (%d+)")
        if n then
            n, v = tonumber(n), tonumber(v)
            mem:write_u8(48995 + n, v)
            goto continue
        end
        do
        -- "@n command" puts the player at n first, with no hazard near
        local at, rest = c:match("^@(%d+) (.*)")
        if at then
            put_pos(tonumber(at))
            mem:write_u8(48995 + 88, 105)
            mem:write_u8(48995 + 83, 0)
            mem:write_u8(48995 + 84, 0)
            for i = 61, 69 do mem:write_u8(48995 + i, 20) end
            c = rest
        end
        for ch in c:gmatch(".") do key(ch) end
        key("ENTER")
        wait(3)
        while not idle() do
            dump(c .. " (end)")
            c = "Y"
            down("Y")
            while line() == 720 do wait(1) end
            up()
        end
        dump(c)
        end
        ::continue::
    end
    out:write("DONE\n")
    out:close()
    m:exit()
end)
emu.register_frame_done(function()
    if coroutine.status(co) == "dead" then return end
    local ok, e = coroutine.resume(co)
    if not ok then out:write("ERR ", tostring(e), "\n"); out:close(); m:exit() end
end)
