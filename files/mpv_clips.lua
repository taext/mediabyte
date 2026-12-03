-- Seek between clips that share the same open media file.
local mp = require "mp"
local ranges = {}
local current = 1
local seeking = false

mp.register_event("file-loaded", function()
    ranges = {}
    current = 1
    seeking = false
    local options = mp.get_property_native("options/script-opts", {})
    for start_time, end_time in (options["mediabyte-clips"] or ""):gmatch("([%d.]+):([%d.]+)") do
        ranges[#ranges + 1] = {tonumber(start_time), tonumber(end_time)}
    end
end)

mp.register_event("playback-restart", function()
    seeking = false
end)

mp.observe_property("time-pos", "number", function(_, position)
    local clip = ranges[current]
    local next_clip = ranges[current + 1]
    if not seeking and position and clip and position >= clip[2] then
        if next_clip then
            current = current + 1
            if clip[2] ~= next_clip[1] then
                seeking = true
                mp.commandv("seek", next_clip[1], "absolute+exact")
            end
        else
            ranges = {}
            mp.commandv("playlist-next", "force")
        end
    end
end)

mp.register_event("end-file", function()
    ranges = {}
end)
