-- AssembleHotel: run once from the Studio COMMAND BAR with:
--   require(game.ServerStorage.AssembleHotel)()
-- Needs in ServerStorage: HotelLayout (ModuleScript). Needs in Workspace: HotelShell, HotelProps (the imported GLBs).
-- It fixes import scale and rotation using the two markers, places every prop, adds lights and tags.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local LIGHTS = { -- brightness, range, colour
	sconce = {1.1, 16, Color3.fromRGB(255, 170, 95)}, lamp = {1, 14, Color3.fromRGB(255, 175, 100)},
	ceiling = {1.2, 24, Color3.fromRGB(255, 195, 135)}, hall = {0.8, 20, Color3.fromRGB(255, 175, 105)},
	bath = {1, 16, Color3.fromRGB(200, 255, 230)}, exit = {1.2, 14, Color3.fromRGB(255, 40, 25)},
	vending = {1.2, 14, Color3.fromRGB(255, 190, 120)}, chandelier = {1.8, 36, Color3.fromRGB(255, 180, 105)},
	lift = {1.4, 18, Color3.fromRGB(255, 225, 170)}, boiler = {2, 24, Color3.fromRGB(255, 70, 30)},
}

local function find(root, name)
	local part = root:FindFirstChild(name, true)
	while part and not part:IsA("BasePart") do part = part:FindFirstChildWhichIsA("BasePart", true) end
	return part or error(root.Name .. " is missing '" .. name .. "'. Re-import the GLB without merging meshes.")
end

-- where the importer put things: scale + a transform from "design space" to where it landed
local function measure(root)
	local a, b = find(root, "Marker_A"), find(root, "Marker_B")
	local d = b.Position - a.Position
	local scale = d.Magnitude / 40
	assert(scale > 0, "Markers are on top of each other")
	assert(math.abs(d.Y) < d.Magnitude * 0.01, root.Name .. " was imported lying on its side. Re-import with World Up = Top.")
	local yaw = math.atan2(-d.Z, d.X)
	return scale, CFrame.new(a.Position) * CFrame.Angles(0, yaw, 0)
end

local function finish(part, collide)
	part.Anchored = true
	part.CanCollide = collide
	pcall(function() part.CollisionFidelity = Enum.CollisionFidelity.Box end)
end

return function()
	local data = require(script.Parent.HotelLayout)
	local shell = workspace:FindFirstChild("HotelShell") or error("Import HotelShell.glb into Workspace first")
	local kit = workspace:FindFirstChild("HotelProps") or error("Import HotelProps.glb into Workspace first")
	local old = workspace:FindFirstChild("Hotel")
	if old then error("Workspace.Hotel already exists. Delete or rename it before running this again.") end
	local hotel = Instance.new("Model") hotel.Name = "Hotel"
	local walls = Instance.new("Folder") walls.Name = "Shell" walls.Parent = hotel
	local props = Instance.new("Folder") props.Name = "Props" props.Parent = hotel

	local scale, origin = measure(shell)
	for _, p in ipairs(shell:GetDescendants()) do
		if p:IsA("BasePart") and not p.Name:find("^Marker") then
			local c = p:Clone()
			local cf = origin:ToObjectSpace(p.CFrame)
			c.Size = p.Size / scale
			c.CFrame = CFrame.new(cf.Position / scale + Vector3.new(0, -10, 0)) * cf.Rotation
			finish(c, not p.Name:find("^Trim"))
			c.Parent = walls
		end
	end

	local kitScale, kitOrigin = measure(kit)
	local source = {}
	for _, list in pairs(data.Parts) do
		for _, info in ipairs(list) do source[info[1]] = find(kit, info[1]) end
	end
	for i, e in ipairs(data.Layout) do
		local name, room, light, tags = e[1], e[6], e[7], e[8]
		local at = CFrame.new(e[2], e[3], e[4]) * CFrame.Angles(0, e[5], 0)
		local model = Instance.new("Model") model.Name = name
		local main, glow
		for _, info in ipairs(data.Parts[name]) do
			local src = source[info[1]]
			local c = src:Clone()
			c.Size = src.Size / kitScale
			c.CFrame = at * CFrame.new(info[2], info[3], info[4]) * kitOrigin:ToObjectSpace(src.CFrame).Rotation
			local isGlow = info[1]:find("__Glow$") ~= nil
			finish(c, not isGlow and name ~= "DoorFrame" and name ~= "ElevatorFrame" and not tags:find("pickup") and e[3] < 6)
			if isGlow then
				glow = c
				c.Material = Enum.Material.Neon
				if c:IsA("MeshPart") then c.TextureID = "" end
				for _, x in ipairs(c:GetChildren()) do if x:IsA("SurfaceAppearance") then x:Destroy() end end
				c.Color = light ~= "" and LIGHTS[light][3] or Color3.fromRGB(235, 244, 255)
				c.CastShadow = false
			else
				main = c
			end
			c.Parent = model
		end
		if name == "DoorFrame" or name == "ElevatorFrame" then
			-- a box collider would block the doorway, so the frame does not collide
			main.CanCollide = false
		end
		if light ~= "" then
			local l = Instance.new("PointLight")
			l.Brightness, l.Range, l.Color = LIGHTS[light][1], LIGHTS[light][2], LIGHTS[light][3]
			l.Shadows = light == "chandelier" or light == "boiler"
			l.Parent = glow or main
			CollectionService:AddTag(l, "HotelLight") -- your blackout script can switch all of these off
		end
		model.PrimaryPart = main
		if name == "Door" then main.PivotOffset = main.CFrame:ToObjectSpace(at * CFrame.new(-2.8, 0, 0)) end -- hinge
		model:SetAttribute("Room", room)
		for tag in tags:gmatch("%S+") do
			local key, value = tag:match("^(%w+):?(%w*)$")
			model:SetAttribute(key, value ~= "" and value or true)
			CollectionService:AddTag(model, "Hotel_" .. key) -- Hotel_search, Hotel_hide, Hotel_pickup, Hotel_locked ...
		end
		if name == "Door" then CollectionService:AddTag(model, "Hotel_door") end
		model.Parent = props
	end

	local spawn = Instance.new("SpawnLocation")
	spawn.Size, spawn.CFrame = Vector3.new(6, 1, 6), CFrame.new(-11, 0.1, 55)
	spawn.Anchored, spawn.Transparency, spawn.CanCollide = true, 1, false
	spawn.Parent = hotel
	hotel.Parent = workspace
	Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(16, 12, 14), Color3.new()
	Lighting.Brightness, Lighting.ClockTime = 0, 0
	Lighting.FogColor, Lighting.FogStart, Lighting.FogEnd = Color3.fromRGB(8, 5, 6), 30, 170
	shell.Parent, kit.Parent = game.ServerStorage, game.ServerStorage
	print("Hotel assembled:", #walls:GetChildren(), "shell pieces,", #props:GetChildren(), "props")
	return hotel
end
