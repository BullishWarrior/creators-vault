-- BuildTown (ModuleScript in ServerStorage). Builds the town out of plain parts, so there is nothing to import.
-- Used by StoryServer. Returns the town model; the car is Town.Car and Dad's front door is Town.HomeDoor.
local M = Enum.Material
return function(origin: Vector3)
	local town = Instance.new("Model")
	town.Name = "Town"
	-- x = right, d = away from the street, h = height of the middle
	local function part(name, x, h, d, sx, sh, sd, color, mat, shape, parent)
		local p = Instance.new(shape == "Wedge" and "WedgePart" or "Part")
		p.Name, p.Anchored, p.Size = name, true, Vector3.new(sx, sh, sd)
		p.CFrame = CFrame.new(origin + Vector3.new(x, h, -d))
		p.Color, p.Material = Color3.fromRGB(color[1], color[2], color[3]), mat or M.SmoothPlastic
		if shape == "Ball" then p.Shape = Enum.PartType.Ball end
		if shape == "Cylinder" then p.Shape = Enum.PartType.Cylinder end
		p.Parent = parent or town
		return p
	end
	local white, glow = { 250, 244, 230 }, { 255, 207, 122 }
	part("Grass", 0, -1, 40, 300, 2, 200, { 92, 154, 72 }, M.Grass)
	part("Road", 0, 0.05, -6, 300, 0.2, 15, { 74, 77, 85 }, M.Asphalt)
	part("Sidewalk", 0, 0.1, 4.4, 300, 0.4, 5.6, { 201, 192, 176 }, M.Concrete)
	for x = -140, 140, 8 do part("Line", x, 0.17, -6, 3, 0.05, 0.4, white) end
	for _, x in { -150, 150 } do part("Wall", x, 20, 20, 2, 40, 160, white).Transparency = 1 end
	for _, d in { -14.5, 42 } do part("Wall", 0, 20, d, 300, 40, 2, white).Transparency = 1 end

	local function house(x, w, h, wall, roof, door, home)
		local d = 21
		part("House", x, h / 2, d, w, h, 10, wall, M.WoodPlanks)
		local rise, half = w * 0.42, w / 2 + 0.9
		for _, s in { -1, 1 } do
			local r = part("Roof", x + s * half / 2, h + rise / 2, d, 12, rise, half, roof, M.Slate, "Wedge")
			r.CFrame = CFrame.new(r.Position) * CFrame.Angles(0, s * -math.pi / 2, 0) -- tall side in the middle
		end
		part("Frame", x, 2.8, d - 5.1, 5, 5.8, 0.3, white)
		local dr = part(home and "HomeDoor" or "Door", x, 2.7, d - 5.3, 4, 5.4, 0.3, door, M.Wood)
		part("Step", x, 0.35, d - 6.2, 6, 0.6, 2.4, { 185, 176, 162 }, M.Concrete)
		for _, o in { { -0.34, 3.3 }, { 0.34, 3.3 }, { -0.34, h - 2.2 }, { 0.34, h - 2.2 }, { 0, h - 2.2 } } do
			part("Frame", x + o[1] * w, o[2], d - 5.05, 2.6, 2.6, 0.3, white)
			part("Glass", x + o[1] * w, o[2], d - 5.15, 2.1, 2.1, 0.3, glow, M.Neon)
			part("Bar", x + o[1] * w, o[2], d - 5.25, 0.15, 2.1, 0.3, white)
			part("Bar", x + o[1] * w, o[2], d - 5.25, 2.1, 0.15, 0.3, white)
		end
		part("Chimney", x + w * 0.28, h + w * 0.35, d + 1, 1.5, 4, 1.5, { 156, 90, 68 }, M.Brick)
		return dr
	end
	house(-57, 14, 11, { 190, 170, 205 }, { 74, 79, 99 }, { 201, 83, 63 })
	house(-38, 14, 10.5, { 231, 199, 160 }, { 107, 63, 54 }, { 63, 111, 140 })
	house(-19, 14, 11, { 143, 184, 201 }, { 74, 79, 99 }, { 201, 83, 63 })
	house(0, 16, 11.5, { 242, 215, 154 }, { 168, 72, 58 }, { 47, 122, 90 }, true)
	house(19, 14, 10.5, { 217, 154, 140 }, { 90, 66, 82 }, { 240, 179, 35 })
	house(38, 14, 11.5, { 169, 199, 154 }, { 107, 74, 54 }, { 138, 79, 192 })
	house(57, 14, 11, { 226, 190, 150 }, { 80, 60, 60 }, { 47, 122, 90 })
	for _, x in { -48, -28.5, -9.8, 9.8, 28.5, 48 } do
		local trunk = part("Trunk", x, 2.5, 13, 5, 1.2, 1.2, { 107, 69, 40 }, M.Wood, "Cylinder")
		trunk.CFrame = CFrame.new(trunk.Position) * CFrame.Angles(0, 0, math.pi / 2)
		part("Leaves", x, 7, 13, 6, 6, 6, { 79, 143, 58 }, M.Grass, "Ball")
		part("Leaves", x + 1.6, 9, 13, 4, 4, 4, { 100, 168, 72 }, M.Grass, "Ball")
	end
	for _, x in { -43, -14.5, 14.5, 43 } do
		part("Pole", x, 4.5, 2.6, 0.35, 9, 0.35, { 43, 46, 54 }, M.Metal)
		local lamp = part("Lamp", x, 9.3, 2.6, 1.3, 1.3, 1.3, { 255, 226, 160 }, M.Neon, "Ball")
		local l = Instance.new("PointLight")
		l.Range, l.Brightness, l.Color, l.Parent = 26, 1.5, Color3.fromRGB(255, 210, 140), lamp
	end

	local car = Instance.new("Model")
	car.Name = "Car"
	local red, cx, cd = { 200, 64, 47 }, 9, -3
	local function cp(n, x, h, d, sx, sh, sd, c, m, s) return part(n, cx + x, h, cd + d, sx, sh, sd, c, m, s, car) end
	local body = cp("Body", 0, 1.9, 0, 10.4, 1.7, 4.6, red)
	cp("Cabin", 0.7, 3.5, 0, 6.6, 1.7, 4.1, red)
	for _, s in { -1, 1 } do
		cp("Glass", -0.9, 3.55, s * 1.98, 2.6, 1.2, 0.25, { 36, 55, 70 }, M.Glass)
		cp("Glass", 2.2, 3.55, s * 1.98, 2.6, 1.2, 0.25, { 36, 55, 70 }, M.Glass)
		cp("Stripe", 0, 1.9, s * 2.28, 10.2, 0.2, 0.1, white)
		cp("Light", -5.2, 2.1, s * 1.5, 0.2, 0.5, 0.9, { 255, 240, 192 }, M.Neon)
		for _, x in { -3.2, 3.2 } do
			local w = cp("Wheel", x, 1.05, s * 2.05, 0.8, 1.9, 1.9, { 29, 30, 34 }, nil, "Cylinder")
			w.CFrame = CFrame.new(w.Position) * CFrame.Angles(0, math.pi / 2, 0)
		end
	end
	car.PrimaryPart = body
	car.Parent = town
	-- four boxes on the lawn that the players load onto the roof
	local boxes = Instance.new("Folder")
	boxes.Name = "Boxes"
	boxes.Parent = town
	for i, b in { { -8, 9, 2.2, 1.6, 2.6, { 140, 90, 48 } }, { -3, 10.5, 2, 1.4, 2.4, { 46, 143, 134 } }, { 5, 10.5, 1.8, 1.7, 2.6, { 199, 154, 92 } }, { -13, 6, 2.2, 1.3, 2, { 217, 166, 58 } } } do
		local p = part("Box" .. i, b[1], b[4] / 2 + 0.1, b[2], b[3], b[4], b[5], b[6], M.Cardboard, nil, boxes)
		p:SetAttribute("OnCar", Vector3.new(cx - 3 + i * 1.9 - 1, 4.35 + b[4] / 2, -cd))
	end
	town.Parent = workspace
	return town
end
