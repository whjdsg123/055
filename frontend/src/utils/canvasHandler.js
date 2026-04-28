import { fabric } from 'fabric'

const ELEMENT_SIZE = 50
const PIN_RADIUS = 6
const GRID_SIZE = 25

const ELEMENT_COLORS = {
  battery: '#e74c3c',
  resistor: '#3498db',
  bulb: '#f39c12',
  switch: '#27ae60',
  wire: '#95a5a6',
  ammeter: '#8e44ad',
  voltmeter: '#16a085'
}

let elementsMap = new Map()
let wiresMap = new Map()
let animationFrame = null

export function initCanvas(canvas, container) {
  if (!canvas || !container) return

  const width = container.clientWidth
  const height = container.clientHeight

  canvas.setWidth(width)
  canvas.setHeight(height)
  canvas.selection = true
  canvas.preserveObjectStacking = true

  canvas.on('object:selected', (e) => {
    const target = e.target
    if (target && target.elementData) {
      if (canvas.onElementSelect) {
        canvas.onElementSelect(target.elementData)
      }
    }
  })

  canvas.on('object:moving', (e) => {
    const target = e.target
    if (target && target.elementData) {
      target.left = Math.round(target.left / GRID_SIZE) * GRID_SIZE
      target.top = Math.round(target.top / GRID_SIZE) * GRID_SIZE
    }
  })

  canvas.on('object:modified', (e) => {
    const target = e.target
    if (target && target.elementData && elementsMap.has(target.elementData.id)) {
      const elementData = elementsMap.get(target.elementData.id)
      elementData.x = target.left
      elementData.y = target.top
      elementData.rotation = target.angle || 0
      
      updateConnectedWires(canvas, target.elementData.id)
    }
  })

  canvas.on('mouse:down', (e) => {
    const target = e.target
    const pointer = canvas.getPointer(e.e)

    if (target && target.pinInfo) {
      e.e.stopPropagation()
      if (canvas.onPinClick) {
        canvas.onPinClick(target.pinInfo)
      }
      target.set('fill', '#409eff')
      canvas.renderAll()
      setTimeout(() => {
        target.set('fill', '#333')
        canvas.renderAll()
      }, 200)
    }
  })

  canvas.renderAll()
}

export function addElementToCanvas(canvas, elementData, onElementSelect, onPinClick) {
  if (!canvas || !elementData) return null

  const group = createElementGroup(elementData)
  if (!group) return null

  elementsMap.set(elementData.id, elementData)
  canvas.onElementSelect = onElementSelect
  canvas.onPinClick = onPinClick

  canvas.add(group)
  canvas.renderAll()

  return group
}

function createElementGroup(elementData) {
  const { type, x, y, rotation } = elementData
  const objects = []

  let mainShape = null
  let label = null

  switch (type) {
    case 'battery':
      mainShape = createBatteryShape()
      label = new fabric.Text(`${elementData.voltage || 1.5}V`, {
        fontSize: 10,
        fill: '#fff',
        originX: 'center',
        originY: 'top',
        top: 30
      })
      break

    case 'resistor':
      mainShape = createResistorShape()
      label = new fabric.Text(`${elementData.resistance || 10}Ω`, {
        fontSize: 10,
        fill: '#fff',
        originX: 'center',
        originY: 'top',
        top: 30
      })
      break

    case 'bulb':
      mainShape = createBulbShape()
      label = new fabric.Text(`${elementData.resistance || 20}Ω`, {
        fontSize: 10,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 35
      })
      break

    case 'switch':
      mainShape = createSwitchShape(elementData.isClosed)
      label = new fabric.Text(elementData.isClosed ? '闭合' : '断开', {
        fontSize: 10,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 30
      })
      break

    case 'wire':
      mainShape = createWireShape()
      break

    case 'ammeter':
      mainShape = createMeterShape('A')
      label = new fabric.Text('电流表', {
        fontSize: 10,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 30
      })
      break

    case 'voltmeter':
      mainShape = createMeterShape('V')
      label = new fabric.Text('电压表', {
        fontSize: 10,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 30
      })
      break

    default:
      mainShape = new fabric.Rect({
        width: ELEMENT_SIZE,
        height: ELEMENT_SIZE,
        fill: '#ccc',
        rx: 5
      })
  }

  if (mainShape) {
    objects.push(mainShape)
  }
  if (label) {
    objects.push(label)
  }

  const pins = createPins(type, elementData.id)
  objects.push(...pins)

  const group = new fabric.Group(objects, {
    left: x - ELEMENT_SIZE / 2,
    top: y - ELEMENT_SIZE / 2,
    angle: rotation || 0,
    originX: 'center',
    originY: 'center',
    hasControls: true,
    hasBorders: true,
    selectable: true
  })

  group.elementData = { ...elementData }
  group.setCoords()

  return group
}

function createBatteryShape() {
  const path = new fabric.Path('M 10 15 L 10 35 M 10 25 L 35 25 M 35 15 L 35 35 M 40 20 L 40 30', {
    stroke: ELEMENT_COLORS.battery,
    strokeWidth: 3,
    fill: 'transparent',
    originX: 'center',
    originY: 'center'
  })

  const positiveSign = new fabric.Text('+', {
    fontSize: 12,
    fill: ELEMENT_COLORS.battery,
    left: 30,
    top: 10,
    originX: 'center',
    originY: 'center'
  })

  const negativeSign = new fabric.Text('-', {
    fontSize: 12,
    fill: ELEMENT_COLORS.battery,
    left: 15,
    top: 10,
    originX: 'center',
    originY: 'center'
  })

  return new fabric.Group([path, positiveSign, negativeSign], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createResistorShape() {
  const path = new fabric.Path('M 5 25 L 10 25 L 12 15 L 18 35 L 24 15 L 30 35 L 36 15 L 40 25 L 45 25', {
    stroke: ELEMENT_COLORS.resistor,
    strokeWidth: 3,
    fill: 'transparent',
    originX: 'center',
    originY: 'center'
  })

  return path
}

function createBulbShape() {
  const bulbCircle = new fabric.Circle({
    radius: 18,
    fill: '#fff',
    stroke: ELEMENT_COLORS.bulb,
    strokeWidth: 2,
    originX: 'center',
    originY: 'center'
  })

  const filament = new fabric.Path('M 10 20 Q 18 30, 25 20 Q 32 30, 40 20', {
    stroke: ELEMENT_COLORS.bulb,
    strokeWidth: 2,
    fill: 'transparent'
  })

  const base = new fabric.Rect({
    width: 20,
    height: 10,
    fill: '#95a5a6',
    left: 15,
    top: 35,
    rx: 2
  })

  return new fabric.Group([bulbCircle, filament, base], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createSwitchShape(isClosed) {
  const leftContact = new fabric.Line([5, 25, 15, 25], {
    stroke: ELEMENT_COLORS.switch,
    strokeWidth: 3
  })

  const rightContact = new fabric.Line([35, 25, 45, 25], {
    stroke: ELEMENT_COLORS.switch,
    strokeWidth: 3
  })

  const contact1 = new fabric.Circle({
    radius: 4,
    fill: ELEMENT_COLORS.switch,
    left: 15,
    top: 25,
    originX: 'center',
    originY: 'center'
  })

  const contact2 = new fabric.Circle({
    radius: 4,
    fill: ELEMENT_COLORS.switch,
    left: 35,
    top: 25,
    originX: 'center',
    originY: 'center'
  })

  const lever = isClosed
    ? new fabric.Line([15, 25, 35, 25], {
        stroke: ELEMENT_COLORS.switch,
        strokeWidth: 3
      })
    : new fabric.Line([15, 25, 35, 10], {
        stroke: ELEMENT_COLORS.switch,
        strokeWidth: 3
      })

  return new fabric.Group([leftContact, rightContact, contact1, contact2, lever], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createWireShape() {
  return new fabric.Line([5, 25, 45, 25], {
    stroke: ELEMENT_COLORS.wire,
    strokeWidth: 4,
    originX: 'center',
    originY: 'center'
  })
}

function createMeterShape(type) {
  const circle = new fabric.Circle({
    radius: 20,
    fill: '#fff',
    stroke: ELEMENT_COLORS[type === 'A' ? 'ammeter' : 'voltmeter'],
    strokeWidth: 3,
    originX: 'center',
    originY: 'center'
  })

  const label = new fabric.Text(type, {
    fontSize: 16,
    fontWeight: 'bold',
    fill: ELEMENT_COLORS[type === 'A' ? 'ammeter' : 'voltmeter'],
    originX: 'center',
    originY: 'center'
  })

  return new fabric.Group([circle, label], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createPins(elementType, elementId) {
  const pins = []
  
  const pinPositions = [
    { x: 0, y: ELEMENT_SIZE / 2, label: 'left' },
    { x: ELEMENT_SIZE, y: ELEMENT_SIZE / 2, label: 'right' }
  ]

  if (elementType === 'switch') {
    pinPositions.push(
      { x: ELEMENT_SIZE / 2, y: 0, label: 'top' },
      { x: ELEMENT_SIZE / 2, y: ELEMENT_SIZE, label: 'bottom' }
    )
  }

  pinPositions.forEach((pos, index) => {
    const pin = new fabric.Circle({
      radius: PIN_RADIUS,
      fill: '#333',
      stroke: '#fff',
      strokeWidth: 1,
      left: pos.x - PIN_RADIUS,
      top: pos.y - PIN_RADIUS,
      selectable: true,
      hoverCursor: 'pointer'
    })

    pin.pinInfo = {
      elementId: elementId,
      pinIndex: index,
      pinLabel: pos.label
    }

    pins.push(pin)
  })

  return pins
}

export function connectWires(canvas, connection) {
  if (!canvas || !connection) return

  const { from, to } = connection
  
  const fromElement = findElementOnCanvas(canvas, from.elementId)
  const toElement = findElementOnCanvas(canvas, to.elementId)

  if (!fromElement || !toElement) return

  const fromPinPos = getPinPosition(fromElement, from.pinIndex)
  const toPinPos = getPinPosition(toElement, to.pinIndex)

  const wire = new fabric.Line([fromPinPos.x, fromPinPos.y, toPinPos.x, toPinPos.y], {
    stroke: ELEMENT_COLORS.wire,
    strokeWidth: 3,
    selectable: false,
    evented: false
  })

  wire.connectionId = connection.id
  wire.connection = connection

  wiresMap.set(connection.id, {
    wire: wire,
    fromElement: fromElement,
    toElement: toElement,
    fromPinIndex: from.pinIndex,
    toPinIndex: to.pinIndex
  })

  canvas.add(wire)
  wire.sendToBack()
  canvas.renderAll()
}

function findElementOnCanvas(canvas, elementId) {
  if (!canvas) return null
  
  const objects = canvas.getObjects()
  for (const obj of objects) {
    if (obj.elementData && obj.elementData.id === elementId) {
      return obj
    }
  }
  return null
}

function getPinPosition(element, pinIndex) {
  if (!element || !element.getObjects) return { x: 0, y: 0 }

  const objects = element.getObjects()
  const pinObjects = objects.filter(obj => obj.pinInfo)
  
  if (pinObjects[pinIndex]) {
    const pin = pinObjects[pinIndex]
    const pinCenterX = pin.left + pin.radius
    const pinCenterY = pin.top + pin.radius
    
    const matrix = element.calcTransformMatrix()
    const transformedPoint = fabric.util.transformPoint(
      { x: pinCenterX, y: pinCenterY },
      matrix
    )
    
    return transformedPoint
  }

  return { x: element.left + ELEMENT_SIZE / 2, y: element.top + ELEMENT_SIZE / 2 }
}

function updateConnectedWires(canvas, elementId) {
  wiresMap.forEach((wireData, connectionId) => {
    const { wire, fromElement, toElement, fromPinIndex, toPinIndex } = wireData
    
    if (fromElement.elementData?.id === elementId || toElement.elementData?.id === elementId) {
      const fromPos = getPinPosition(fromElement, fromPinIndex)
      const toPos = getPinPosition(toElement, toPinIndex)
      
      wire.set({
        x1: fromPos.x,
        y1: fromPos.y,
        x2: toPos.x,
        y2: toPos.y
      })
      
      wire.setCoords()
    }
  })
  
  canvas.renderAll()
}

export function runSimulation(canvas, results) {
  if (!canvas || !results) return

  stopAnimation()

  const animate = () => {
    updateCanvas(canvas, results)
    animationFrame = requestAnimationFrame(animate)
  }

  animate()
}

export function stopAnimation() {
  if (animationFrame) {
    cancelAnimationFrame(animationFrame)
    animationFrame = null
  }
}

export function updateCanvas(canvas, results) {
  if (!canvas) return

  const objects = canvas.getObjects()

  objects.forEach((obj) => {
    if (obj.elementData) {
      const elementId = obj.elementData.id
      
      if (results && results.elementResults) {
        const elementResult = results.elementResults[elementId]
        
        if (elementResult) {
          updateElementAppearance(obj, elementResult)
        }
      } else {
        resetElementAppearance(obj)
      }
    }

    if (obj.connectionId) {
      if (results && results.currentFlow) {
        updateWireAppearance(obj, results.currentFlow)
      } else {
        resetWireAppearance(obj)
      }
    }
  })

  canvas.renderAll()
}

function updateElementAppearance(element, result) {
  if (!element || !element.getObjects) return

  const objects = element.getObjects()
  
  if (element.elementData.type === 'bulb') {
    const brightness = Math.min(Math.abs(result.current || 0) * 50, 1)
    
    objects.forEach((obj) => {
      if (obj instanceof fabric.Circle && obj.radius >= 15) {
        const glowColor = `rgba(255, 200, 50, ${brightness})`
        obj.set('fill', brightness > 0 ? glowColor : '#fff')
        obj.set('shadow', brightness > 0 ? `0 0 ${20 * brightness}px rgba(255, 200, 50, ${brightness})` : null)
      }
      
      if (obj instanceof fabric.Path && obj.stroke === '#f39c12') {
        obj.set('stroke', brightness > 0 ? '#ff6600' : '#f39c12')
        obj.set('strokeWidth', brightness > 0 ? 4 : 2)
      }
    })
  }

  if (element.elementData.type === 'wire' || element.elementData.type === 'ammeter') {
    if (result.current !== undefined) {
      element.set('stroke', Math.abs(result.current) > 0 ? '#27ae60' : ELEMENT_COLORS[element.elementData.type])
    }
  }
}

function resetElementAppearance(element) {
  if (!element || !element.getObjects) return

  const objects = element.getObjects()
  
  if (element.elementData.type === 'bulb') {
    objects.forEach((obj) => {
      if (obj instanceof fabric.Circle && obj.radius >= 15) {
        obj.set('fill', '#fff')
        obj.set('shadow', null)
      }
      
      if (obj instanceof fabric.Path && obj.stroke === '#ff6600') {
        obj.set('stroke', '#f39c12')
        obj.set('strokeWidth', 2)
      }
    })
  }
}

function updateWireAppearance(wire, currentFlow) {
  if (!wire) return
  
  wire.set('stroke', currentFlow ? '#27ae60' : ELEMENT_COLORS.wire)
  wire.set('strokeWidth', currentFlow ? 4 : 3)
}

function resetWireAppearance(wire) {
  if (!wire) return
  
  wire.set('stroke', ELEMENT_COLORS.wire)
  wire.set('strokeWidth', 3)
}

export function clearCanvas(canvas) {
  if (!canvas) return
  
  stopAnimation()
  elementsMap.clear()
  wiresMap.clear()
  canvas.clear()
  canvas.renderAll()
}

export function getElementsMap() {
  return elementsMap
}

export function getWiresMap() {
  return wiresMap
}
