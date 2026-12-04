-- Seek between clips and skip SponsorBlock segments within their bounds.
local mp = require "mp"
local utils = require "mp.utils"
local ranges = {}
local current = 1
local seeking = false
local segments = {}
local lookup
local file_end

local function reset()
    if lookup then
        mp.abort_async_command(lookup)
        lookup = nil
    end
    ranges = {}
    segments = {}
    current = 1
    seeking = false
    file_end = nil
end

local function update_position(position)
    if seeking or not position then
        return
    end

    local clip = ranges[current]
    local clip_end = clip and clip[2] or file_end
    local skip_to
    for _, segment in ipairs(segments) do
        if position >= segment[1] and position < segment[2] then
            skip_to = math.max(skip_to or 0, segment[2])
        end
    end

    local clip_finished = clip and position >= clip[2]
    if clip_finished or (clip_end and skip_to and skip_to >= clip_end) then
        local next_clip = ranges[current + 1]
        if next_clip then
            current = current + 1
            if not clip_finished or clip[2] ~= next_clip[1] then
                seeking = true
                mp.commandv("seek", next_clip[1], "absolute+exact")
            end
        else
            seeking = true
            mp.commandv("playlist-next", "force")
        end
    elseif skip_to then
        seeking = true
        local duration = mp.get_property_number("duration")
        if duration and skip_to >= duration then
            mp.commandv("playlist-next", "force")
        else
            mp.commandv("seek", skip_to, "absolute+exact")
        end
    end
end

mp.register_event("file-loaded", function()
    reset()
    local options = mp.get_property_native("options/script-opts", {})
    for start_time, end_time in (options["mediabyte-clips"] or ""):gmatch("([%d.]+):([%d.]+)") do
        ranges[#ranges + 1] = {tonumber(start_time), tonumber(end_time)}
    end

    local video_id = mp.get_property("path", ""):match("^https://www%.youtube%.com/watch%?v=([%w_%-]+)$")
    if options["mediabyte-sponsorblock"] ~= "yes" or not video_id then
        return
    end

    local request
    request = mp.command_native_async({
        name = "subprocess",
        playback_only = true,
        capture_stdout = true,
        capture_stderr = true,
        args = {
            "curl", "--fail", "--silent", "--max-time", "5",
            "https://sponsor.ajay.app/api/skipSegments?category=sponsor&videoID=" .. video_id,
        },
    }, function(success, result)
        if lookup ~= request then
            return
        end
        lookup = nil
        if not success or not result or result.status ~= 0 then
            return
        end
        local data = utils.parse_json(result.stdout or "")
        if type(data) ~= "table" then
            return
        end
        file_end = tonumber(mp.get_property("options/end"))
        for _, entry in ipairs(data) do
            local segment = type(entry) == "table" and entry.segment
            if type(segment) == "table" and type(segment[1]) == "number"
                and type(segment[2]) == "number" and segment[1] >= 0 and segment[2] > segment[1] then
                segments[#segments + 1] = segment
            end
        end
        update_position(mp.get_property_number("time-pos"))
    end)
    lookup = request
end)

mp.register_event("playback-restart", function()
    seeking = false
    update_position(mp.get_property_number("time-pos"))
end)

mp.observe_property("time-pos", "number", function(_, position)
    update_position(position)
end)

mp.register_event("end-file", reset)
