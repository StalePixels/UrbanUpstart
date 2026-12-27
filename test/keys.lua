-- The probe of keys.scn: the input line, its history, the GRAPH key, and SAVE
-- and LOAD. Writes one line for each check to UU_LOG, and DONE at the end.
local pinesy = ...
local out = assert(io.open(os.getenv("UU_LOG"), "w"))
local m = manager.machine
local mem = m.devices[":maincpu"].spaces["program"]
local POS, INPUTS, FLAGS = 11, 13, 16           -- uu_state_t in src/uu.h
local uu

local function wait(n) for _ = 1, n do coroutine.yield() end end
local function stage() return mem:read_u8(uu + 8) end
local function flag(n) return mem:read_u8(uu + FLAGS + n - 60) end
local function row(r)
    local t = {}
    for col = 0, 31 do
        local c = mem:read_u8(0x6000 + ((r + 4) * 40 + col + 4) * 2)
        t[#t + 1] = c == 132 and "_" or string.char(c)      -- the cursor
    end
    return (table.concat(t):gsub(" +$", ""))
end
local function cursor()     -- the column with the cursor's colours, or nil
    for col = 0, 31 do
        if mem:read_u8(0x6000 + (25 * 40 + col + 4) * 2 + 1) == 0x0c then return col end
    end
end
local function layer2()     -- a sum of the picture, 16K of bank 9
    local s, sum = pinesy.ram_read(0x40000 + 18 * 0x2000, 72 * 256), 0
    for i = 1, #s do sum = (sum * 31 + s:byte(i)) % 1000003 end
    return sum
end
local function typed(text)
    pinesy.type(text)
    repeat wait(1) until not pinesy.typing()
    wait(4)
end
local function enter(text)
    local n = mem:read_u8(uu + INPUTS)
    typed(text .. "{ENTER}")
    while stage() ~= 5 or mem:read_u8(uu + INPUTS) == n do wait(1) end
    wait(4)
end
local function check(name, got, want)
    out:write(got == want and "ok   " or "FAIL ", name, ": ", tostring(got), got == want and "" or ", not " .. tostring(want), "\n")
    out:flush()
end

-- The title against its text in the TAP, 452 bytes at 31504 from page 32.
local function title()
    local r, wrong = 0, 0
    for text in (pinesy.ram_read(0x40000 + 32 * 0x2000 + 31504, 452) .. "\r"):gmatch("([^\r]*)\r") do
        if row(r) ~= text:gsub(" +$", "") then wrong = wrong + 1 end
        r = r + 1
    end
    check("lines of the title that differ", wrong, 0)
end

local co = coroutine.create(function()
    repeat
        wait(10)
        for a = 0x8000, 0xbf00 do
            if mem:read_u32(a) == 0x54535555 and mem:read_u32(a + 4) == 0x00455441 then uu = a end
        end
    until uu
    while stage() ~= 5 do
        if stage() == 4 then
            wait(10)
            if row(21):find("%S") then title() end
            typed("{SPACE}")
        end
        wait(5)
    end
    check("an empty line", row(21), ">_")
    typed("TAKE DUNGARES")
    check("letters", row(21), ">TAKE DUNGARES_")
    typed("{LEFT}")
    check("left", cursor(), 13)
    typed("E")
    check("insert", row(21), ">TAKE DUNGAREES")
    typed("{LEFT}{LEFT}{DELETE}{RIGHT}{RIGHT}{RIGHT}{RIGHT}{RIGHT}")
    check("delete, and right to the end", row(21), ">TAKE DUNGAEES_")
    typed("{LEFT}{LEFT}{LEFT}R")
    check("insert again", row(21), ">TAKE DUNGAREES")
    enter("")
    check("the edited command", flag(105), 0)
    enter("WEAR DUNGAREES")
    enter("I")

    typed("{UP}")
    check("up", row(21), ">I_")
    typed("{UP}{UP}")
    check("up twice more", row(21), ">TAKE DUNGAREES_")
    typed("{UP}")
    check("up at the oldest", row(21), ">TAKE DUNGAREES_")
    typed("{DOWN}")
    check("down", row(21), ">WEAR DUNGAREES_")
    typed("{DOWN}{DOWN}")
    check("down to the new line", row(21), ">_")
    typed("ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGH")
    check("30 characters at most", row(21), ">ABCDEFGHIJKLMNOPQRSTUVWXYZABCD_")

    local inputs = mem:read_u8(uu + INPUTS)
    local first = layer2()
    typed(os.getenv("UU_GRAPH"))
    wait(100)
    local second = layer2()
    check("GRAPH changes the picture", first ~= second, true)
    check("GRAPH keeps the text", row(21), ">ABCDEFGHIJKLMNOPQRSTUVWXYZABCD_")
    typed(os.getenv("UU_GRAPH"))
    wait(100)
    check("GRAPH again", layer2(), first)
    check("GRAPH takes no turn", mem:read_u8(uu + INPUTS), inputs)
    typed("{LEFT}")
    check("left is not GRAPH", cursor(), 30)
    for _ = 1, 30 do typed("{DELETE}") end
    typed("{RIGHT}{DELETE}")

    enter("N")
    check("moved", mem:read_u8(uu + POS), 21)
    enter("SAVE")
    check("save", row(19), "ok")
    enter("D")
    enter("TAKE OFF DUNGAREES")
    check("changed", flag(88), 0)
    enter("LOAD")
    check("load: location", mem:read_u8(uu + POS), 21)
    check("load: worn", flag(88), 105)
    enter("I")
    out:write("DONE\n")
    out:close()
    m:exit()
end)
uu_keys = emu.add_machine_frame_notifier(function()
    if m.time:as_double() < 7 or coroutine.status(co) == "dead" then return end
    local ok, e = coroutine.resume(co)
    if not ok then out:write("ERR ", tostring(e), "\n"); out:close(); m:exit() end
end)
