import { fabric } from 'fabric'

const ELEMENT_SIZE = 50
const PIN_RADIUS = 7
const GRID_SIZE = 25
const WIRE_ANIMATION_SPEED = 0.02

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

let isConnecting = false
let connectingStartPin = null
let connectingLine = null
let connectionCallbacks = {
  onStart: null,
  onComplete: null,
  onCancel: null
}

let currentSimulationResults = null

export function initCanvas(canvas, container) {
  if (!canvas || !container) return

  const width = container.clientWidth
  const height = container.clientHeight

  canvas.setWidth(width)
  canvas.setHeight(height)
  canvas.selection = true
  canvas.preserveObjectStacking = true
  canvas.hoverCursor = 'default'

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
      e.e.preventDefault()
      startConnecting(canvas, target, pointer)
    }
  })

  canvas.on('mouse:move', (e) => {
    if (isConnecting && connectingLine) {
      const pointer = canvas.getPointer(e.e)
      updateConnectingLine(canvas, pointer)
    }
  })

  canvas.on('mouse:up', (e) => {
    const target = e.target
    const pointer = canvas.getPointer(e.e)

    if (isConnecting) {
      if (target && target.pinInfo && target.pinInfo !== connectingStartPin) {
        if (target.pinInfo.elementId !== connectingStartPin.elementId) {
          completeConnection(canvas, target.pinInfo)
        } else {
          cancelConnection(canvas)
        }
      } else {
        checkPinNearbyAndConnect(canvas, pointer)
      }
    }
  })

  canvas.on('selection:cleared', () => {
    if (canvas.onElementSelect) {
      canvas.onElementSelect(null)
    }
  })

  canvas.renderAll()
}

export function setConnectionCallbacks(callbacks) {
  connectionCallbacks = { ...connectionCallbacks, ...callbacks }
}

function startConnecting(canvas, pinObject, pointer) {
  isConnecting = true
  connectingStartPin = pinObject.pinInfo

  pinObject.set('fill', '#409eff')
  pinObject.set('stroke', '#fff')
  pinObject.set('strokeWidth', 2)

  const pinPos = getPinWorldPosition(pinObject)

  connectingLine = new fabric.Line([pinPos.x, pinPos.y, pinPos.x, pinPos.y], {
    stroke: '#409eff',
    strokeWidth: 3,
    strokeDashArray: [8, 4],
    selectable: false,
    evented: false,
    opacity: 0.8
  })

  canvas.add(connectingLine)
  canvas.renderAll()

  if (connectionCallbacks.onStart) {
    connectionCallbacks.onStart(connectingStartPin)
  }
}

function updateConnectingLine(canvas, pointer) {
  if (!connectingLine) return

  connectingLine.set({
    x2: pointer.x,
    y2: pointer.y
  })

  canvas.renderAll()
}

function completeConnection(canvas, endPinInfo) {
  if (!connectingStartPin) return

  const connection = {
    id: `connection_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
    from: connectingStartPin,
    to: endPinInfo
  }

  connectWires(canvas, connection)

  if (connectionCallbacks.onComplete) {
    connectionCallbacks.onComplete(connection)
  }

  resetConnectionState(canvas)
}

function cancelConnection(canvas) {
  if (connectionCallbacks.onCancel) {
    connectionCallbacks.onCancel()
  }

  resetConnectionState(canvas)
}

function checkPinNearbyAndConnect(canvas, pointer) {
  const objects = canvas.getObjects()
  const SNAP_DISTANCE = 20

  for (const obj of objects) {
    if (obj.pinInfo && obj.pinInfo !== connectingStartPin) {
      const pinPos = getPinWorldPosition(obj)
      const distance = Math.sqrt(
        Math.pow(pointer.x - pinPos.x, 2) + 
        Math.pow(pointer.y - pinPos.y, 2)
      )

      if (distance <= SNAP_DISTANCE && obj.pinInfo.elementId !== connectingStartPin.elementId) {
        completeConnection(canvas, obj.pinInfo)
        return
      }
    }
  }

  cancelConnection(canvas)
}

function resetConnectionState(canvas) {
  isConnecting = false
  connectingStartPin = null

  if (connectingLine) {
    canvas.remove(connectingLine)
    connectingLine = null
  }

  const objects = canvas.getObjects()
  for (const obj of objects) {
    if (obj.pinInfo) {
      obj.set('fill', '#333')
      obj.set('stroke', '#fff')
      obj.set('strokeWidth', 1)
    }
  }

  canvas.renderAll()
}

function getPinWorldPosition(pinObject) {
  if (!pinObject) return { x: 0, y: 0 }

  const pinCenterX = pinObject.left + pinObject.radius
  const pinCenterY = pinObject.top + pinObject.radius

  if (pinObject.group) {
    const matrix = pinObject.group.calcTransformMatrix()
    return fabric.util.transformPoint(
      { x: pinCenterX, y: pinCenterY },
      matrix
    )
  }

  return { x: pinCenterX, y: pinCenterY }
}

export function addElementToCanvas(canvas, elementData, onElementSelect, onPinClick) {
  if (!canvas || !elementData) return null

  const group = createElementGroup(elementData)
  if (!group) return null

  elementsMap.set(elementData.id, elementData)
  canvas.onElementSelect = onElementSelect

  canvas.add(group)
  canvas.renderAll()

  return group
}

function createElementGroup(elementData) {
  const { type, x, y, rotation } = elementData
  const objects = []

  let mainShape = null
  let label = null
  let valueLabel = null

  switch (type) {
    case 'battery':
      mainShape = createBatteryShape()
      label = new fabric.Text(`${elementData.voltage || 1.5}V`, {
        fontSize: 10,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 38
      })
      break

    case 'resistor':
      mainShape = createResistorShape()
      label = new fabric.Text(`${elementData.resistance || 10}Ω`, {
        fontSize: 10,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 38
      })
      break

    case 'bulb':
      mainShape = createBulbShape()
      label = new fabric.Text(`${elementData.resistance || 20}Ω`, {
        fontSize: 9,
        fill: '#666',
        originX: 'center',
        originY: 'top',
        top: 42
      })
      break

    case 'switch':
      mainShape = createSwitchShape(elementData.isClosed)
      label = new fabric.Text(elementData.isClosed ? '闭合' : '断开', {
        fontSize: 9,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 38
      })
      break

    case 'wire':
      mainShape = createWireShape()
      break

    case 'ammeter':
      mainShape = createMeterShape('A')
      label = new fabric.Text('电流表', {
        fontSize: 9,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 38
      })
      valueLabel = new fabric.Text('0.00 A', {
        fontSize: 11,
        fontWeight: 'bold',
        fill: ELEMENT_COLORS.ammeter,
        originX: 'center',
        originY: 'center',
        top: 5,
        visible: false
      })
      break

    case 'voltmeter':
      mainShape = createMeterShape('V')
      label = new fabric.Text('电压表', {
        fontSize: 9,
        fill: '#333',
        originX: 'center',
        originY: 'top',
        top: 38
      })
      valueLabel = new fabric.Text('0.00 V', {
        fontSize: 11,
        fontWeight: 'bold',
        fill: ELEMENT_COLORS.voltmeter,
        originX: 'center',
        originY: 'center',
        top: 5,
        visible: false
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
  if (valueLabel) {
    objects.push(valueLabel)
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
    selectable: true,
    borderColor: '#409eff',
    cornerColor: '#409eff'
  })

  group.elementData = { ...elementData }
  group.setCoords()

  return group
}

function createBatteryShape() {
  const body = new fabric.Rect({
    width: 35,
    height: 25,
    fill: '#e74c3c',
    stroke: '#c0392b',
    strokeWidth: 2,
    rx: 3,
    left: 5,
    top: 12
  })

  const positiveTerminal = new fabric.Rect({
    width: 8,
    height: 15,
    fill: '#c0392b',
    stroke: '#922b21',
    strokeWidth: 1,
    left: 38,
    top: 17
  })

  const positiveSign = new fabric.Text('+', {
    fontSize: 14,
    fontWeight: 'bold',
    fill: '#fff',
    left: 32,
    top: 15,
    originX: 'center',
    originY: 'center'
  })

  const negativeSign = new fabric.Text('-', {
    fontSize: 14,
    fontWeight: 'bold',
    fill: '#fff',
    left: 12,
    top: 15,
    originX: 'center',
    originY: 'center'
  })

  return new fabric.Group([body, positiveTerminal, positiveSign, negativeSign], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createResistorShape() {
  const body = new fabric.Rect({
    width: 30,
    height: 15,
    fill: '#3498db',
    stroke: '#2980b9',
    strokeWidth: 2,
    rx: 2,
    left: 10,
    top: 17
  })

  const zigzagPath = new fabric.Path('M 12 24 L 14 18 L 18 32 L 22 18 L 26 32 L 30 18 L 34 24 L 38 24', {
    stroke: '#fff',
    strokeWidth: 2,
    fill: 'transparent'
  })

  const leftLead = new fabric.Line([0, 25, 10, 25], {
    stroke: '#2c3e50',
    strokeWidth: 3
  })

  const rightLead = new fabric.Line([40, 25, 50, 25], {
    stroke: '#2c3e50',
    strokeWidth: 3
  })

  return new fabric.Group([body, zigzagPath, leftLead, rightLead], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createBulbShape() {
  const glowLayer = new fabric.Circle({
    radius: 22,
    fill: 'rgba(255, 240, 150, 0)',
    left: 25,
    top: 18,
    originX: 'center',
    originY: 'center',
    selectable: false
  })

  const bulbGlass = new fabric.Circle({
    radius: 18,
    fill: '#fff',
    stroke: '#f39c12',
    strokeWidth: 3,
    left: 25,
    top: 18,
    originX: 'center',
    originY: 'center'
  })

  const filament = new fabric.Group([
    new fabric.Path('M 15 22 Q 20 30, 25 22 Q 30 30, 35 22', {
      stroke: '#e67e22',
      strokeWidth: 2,
      fill: 'transparent'
    })
  ])

  const bulbBase = new fabric.Rect({
    width: 16,
    height: 12,
    fill: '#7f8c8d',
    stroke: '#6c7a7b',
    strokeWidth: 2,
    rx: 2,
    left: 17,
    top: 35
  })

  const baseLines = new fabric.Group([
    new fabric.Line([18, 37, 32, 37], { stroke: '#6c7a7b', strokeWidth: 1 }),
    new fabric.Line([18, 40, 32, 40], { stroke: '#6c7a7b', strokeWidth: 1 }),
    new fabric.Line([18, 43, 32, 43], { stroke: '#6c7a7b', strokeWidth: 1 })
  ])

  return new fabric.Group([glowLayer, bulbGlass, filament, bulbBase, baseLines], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createSwitchShape(isClosed) {
  const contact1 = new fabric.Circle({
    radius: 5,
    fill: '#27ae60',
    stroke: '#1e8449',
    strokeWidth: 2,
    left: 10,
    top: 25,
    originX: 'center',
    originY: 'center'
  })

  const contact2 = new fabric.Circle({
    radius: 5,
    fill: '#27ae60',
    stroke: '#1e8449',
    strokeWidth: 2,
    left: 40,
    top: 25,
    originX: 'center',
    originY: 'center'
  })

  const leftLead = new fabric.Line([0, 25, 6, 25], {
    stroke: '#2c3e50',
    strokeWidth: 3
  })

  const rightLead = new fabric.Line([44, 25, 50, 25], {
    stroke: '#2c3e50',
    strokeWidth: 3
  })

  const lever = isClosed
    ? new fabric.Line([10, 25, 40, 25], {
        stroke: '#27ae60',
        strokeWidth: 4,
        lineCap: 'round'
      })
    : new fabric.Line([10, 25, 38, 8], {
        stroke: '#e74c3c',
        strokeWidth: 4,
        lineCap: 'round'
      })

  const leverCircle = new fabric.Circle({
    radius: 4,
    fill: isClosed ? '#27ae60' : '#e74c3c',
    left: isClosed ? 40 : 38,
    top: isClosed ? 25 : 8,
    originX: 'center',
    originY: 'center'
  })

  return new fabric.Group([contact1, contact2, leftLead, rightLead, lever, leverCircle], {
    width: ELEMENT_SIZE,
    height: ELEMENT_SIZE
  })
}

function createWireShape() {
  return new fabric.Line([5, 25, 45, 25], {
    stroke: ELEMENT_COLORS.wire,
    strokeWidth: 4,
    lineCap: 'round'
  })
}

function createMeterShape(type) {
  const outerCircle = new fabric.Circle({
    radius: 20,
    fill: '#f8f9fa',
    stroke: type === 'A' ? ELEMENT_COLORS.ammeter : ELEMENT_COLORS.voltmeter,
    strokeWidth: 3,
    left: 25,
    top: 20,
    originX: 'center',
    originY: 'center'
  })

  const innerCircle = new fabric.Circle({
    radius: 16,
    fill: '#fff',
    stroke: '#ddd',
    strokeWidth: 1,
    left: 25,
    top: 20,
    originX: 'center',
    originY: 'center'
  })

  const typeLabel = new fabric.Text(type, {
    fontSize: 14,
    fontWeight: 'bold',
    fill: type === 'A' ? ELEMENT_COLORS.ammeter : ELEMENT_COLORS.voltmeter,
    left: 25,
    top: 18,
    originX: 'center',
    originY: 'center'
  })

  const scaleArc = new fabric.Path('M 12 35 A 12 12 0 0 1 38 35', {
    stroke: '#666',
    strokeWidth: 1,
    fill: 'transparent'
  })

  const leftLead = new fabric.Line([0, 20, 6, 20], {
    stroke: '#2c3e50',
    strokeWidth: 3
  })

  const rightLead = new fabric.Line([44, 20, 50, 20], {
    stroke: '#2c3e50',
    strokeWidth: 3
  })

  return new fabric.Group([outerCircle, innerCircle, typeLabel, scaleArc, leftLead, rightLead], {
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
      strokeWidth: 1.5,
      left: pos.x - PIN_RADIUS,
      top: pos.y - PIN_RADIUS,
      selectable: true,
      hoverCursor: 'crosshair',
      perPixelTargetFind: true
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

  const midX = (fromPinPos.x + toPinPos.x) / 2
  const midY = (fromPinPos.y + toPinPos.y) / 2
  const offset = Math.random() * 10 - 5

  const wirePath = new fabric.Path(
    `M ${fromPinPos.x} ${fromPinPos.y} Q ${midX} ${midY + offset} ${toPinPos.x} ${toPinPos.y}`,
    {
      stroke: ELEMENT_COLORS.wire,
      strokeWidth: 4,
      fill: 'transparent',
      selectable: true,
      evented: true,
      hoverCursor: 'pointer',
      perPixelTargetFind: true
    }
  )

  wirePath.connectionId = connection.id
  wirePath.connection = connection
  wirePath.set('shadow', null)

  const animOffset = { offset: 0 }
  wirePath.animState = {
    animOffset: animOffset,
    hasCurrent: false,
    currentValue: 0
  }

  wiresMap.set(connection.id, {
    wire: wirePath,
    fromElement: fromElement,
    toElement: toElement,
    fromPinIndex: from.pinIndex,
    toPinIndex: to.pinIndex
  })

  canvas.add(wirePath)
  wirePath.sendToBack()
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
      
      const midX = (fromPos.x + toPos.x) / 2
      const midY = (fromPos.y + toPos.y) / 2
      
      if (wire.path) {
        wire.path[0][1] = fromPos.x
        wire.path[0][2] = fromPos.y
        wire.path[1][1] = midX
        wire.path[1][2] = midY
        wire.path[1][3] = toPos.x
        wire.path[1][4] = toPos.y
      }
      
      wire.setCoords()
    }
  })
  
  canvas.renderAll()
}

export function setSimulationResults(results) {
  currentSimulationResults = results
}

export function runSimulation(canvas, results) {
  if (!canvas || !results) return

  currentSimulationResults = results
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
  currentSimulationResults = null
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
          updateElementAppearance(obj, elementResult, results)
        }
      } else {
        resetElementAppearance(obj)
      }
    }

    if (obj.connectionId) {
      if (results && results.currentFlow) {
        updateWireAppearance(obj, results)
      } else {
        resetWireAppearance(obj)
      }
    }
  })

  canvas.renderAll()
}

function updateElementAppearance(element, result, fullResults) {
  if (!element || !element.getObjects) return

  const objects = element.getObjects()
  const elementType = element.elementData.type
  
  if (elementType === 'bulb') {
    const current = Math.abs(result.current || 0)
    const brightness = Math.min(current * 80, 1)
    const intensity = Math.min(current * 100, 1)
    
    objects.forEach((obj) => {
      if (obj instanceof fabric.Circle) {
        if (obj.radius >= 20) {
          const glowColor = `rgba(255, 230, 100, ${brightness * 0.6})`
          obj.set('fill', brightness > 0 ? glowColor : '#fff')
          obj.set('shadow', brightness > 0 
            ? `0 0 ${30 * brightness}px rgba(255, 200, 50, ${brightness})` 
            : null)
        }
        else if (obj.radius === 18) {
          const filamentColor = intensity > 0.5 ? '#ff6600' : '#e67e22'
          obj.set('stroke', intensity > 0 ? filamentColor : '#f39c12')
          obj.set('strokeWidth', intensity > 0.5 ? 4 : 2)
        }
      }
      
      if (obj instanceof fabric.Path) {
        obj.set('stroke', intensity > 0.3 ? '#ff6600' : '#e67e22')
        obj.set('strokeWidth', intensity > 0.3 ? 3 : 2)
      }
      
      if (obj instanceof fabric.Group && obj.item(0) instanceof fabric.Path) {
        obj.item(0).set('stroke', intensity > 0.3 ? '#ff6600' : '#e67e22')
        obj.item(0).set('strokeWidth', intensity > 0.3 ? 3 : 2)
      }
    })
  }

  if (elementType === 'ammeter') {
    objects.forEach((obj) => {
      if (obj instanceof fabric.Text && 
          (obj.text === '0.00 A' || obj.text.includes('A') && obj.text !== '电流表')) {
        const current = Math.abs(result.current || 0)
        obj.set('text', `${current.toFixed(3)} A`)
        obj.set('visible', true)
        obj.set('fill', current > 0 ? '#27ae60' : ELEMENT_COLORS.ammeter)
      }
    })
  }

  if (elementType === 'voltmeter') {
    objects.forEach((obj) => {
      if (obj instanceof fabric.Text && 
          (obj.text === '0.00 V' || obj.text.includes('V') && obj.text !== '电压表')) {
        const voltage = Math.abs(result.voltage || 0)
        obj.set('text', `${voltage.toFixed(2)} V`)
        obj.set('visible', true)
        obj.set('fill', voltage > 0 ? '#27ae60' : ELEMENT_COLORS.voltmeter)
      }
    })
  }

  if (elementType === 'switch') {
    const isClosed = result.current > 0 || element.elementData.isClosed
    if (isClosed !== element.elementData.isClosed) {
      element.elementData.isClosed = isClosed
    }
  }
}

function resetElementAppearance(element) {
  if (!element || !element.getObjects) return

  const objects = element.getObjects()
  const elementType = element.elementData.type
  
  if (elementType === 'bulb') {
    objects.forEach((obj) => {
      if (obj instanceof fabric.Circle) {
        if (obj.radius >= 18) {
          obj.set('fill', '#fff')
          obj.set('shadow', null)
        }
        if (obj.radius === 18) {
          obj.set('stroke', '#f39c12')
          obj.set('strokeWidth', 2)
        }
      }
      
      if (obj instanceof fabric.Path) {
        obj.set('stroke', '#e67e22')
        obj.set('strokeWidth', 2)
      }
      
      if (obj instanceof fabric.Group && obj.item(0) instanceof fabric.Path) {
        obj.item(0).set('stroke', '#e67e22')
        obj.item(0).set('strokeWidth', 2)
      }
    })
  }

  if (elementType === 'ammeter' || elementType === 'voltmeter') {
    objects.forEach((obj) => {
      if (obj instanceof fabric.Text) {
        if (obj.text.includes('A') && obj.text !== '电流表') {
          obj.set('text', '0.00 A')
          obj.set('visible', true)
          obj.set('fill', ELEMENT_COLORS.ammeter)
        }
        if (obj.text.includes('V') && obj.text !== '电压表') {
          obj.set('text', '0.00 V')
          obj.set('visible', true)
          obj.set('fill', ELEMENT_COLORS.voltmeter)
        }
      }
    })
  }
}

function updateWireAppearance(wire, results) {
  if (!wire || !wire.animState) return
  
  const currentValue = results.totalCurrent || 0
  const hasCurrent = currentValue > 0
  
  wire.animState.hasCurrent = hasCurrent
  wire.animState.currentValue = currentValue
  
  wire.set('stroke', hasCurrent ? '#27ae60' : ELEMENT_COLORS.wire)
  wire.set('strokeWidth', hasCurrent ? 5 : 4)
  
  if (hasCurrent) {
    wire.animState.animOffset.offset = (wire.animState.animOffset.offset + WIRE_ANIMATION_SPEED) % 1
    
    const intensity = Math.min(currentValue * 50, 1)
    wire.set('shadow', `0 0 ${10 + intensity * 10}px rgba(39, 174, 96, ${0.3 + intensity * 0.5})`)
    
    const dashOffset = wire.animState.animOffset.offset * 20
    wire.set('strokeDashArray', [6, 4])
    wire.set('strokeDashOffset', dashOffset)
  } else {
    wire.set('shadow', null)
    wire.set('strokeDashArray', null)
    wire.set('strokeDashOffset', 0)
  }
}

function resetWireAppearance(wire) {
  if (!wire) return
  
  wire.set('stroke', ELEMENT_COLORS.wire)
  wire.set('strokeWidth', 4)
  wire.set('shadow', null)
  wire.set('strokeDashArray', null)
  wire.set('strokeDashOffset', 0)
  
  if (wire.animState) {
    wire.animState.hasCurrent = false
    wire.animState.currentValue = 0
  }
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

export function isConnectingMode() {
  return isConnecting
}

export function takeScreenshot(canvas, options = {}) {
  if (!canvas) return null
  
  const defaultOptions = {
    format: 'png',
    quality: 0.9,
    includeBackground: true,
    scale: 2
  }
  
  const opts = { ...defaultOptions, ...options }
  
  const originalSelection = canvas.getActiveObject()
  canvas.discardActiveObject()
  
  const dataURL = canvas.toDataURL({
    format: opts.format,
    quality: opts.quality,
    multiplier: opts.scale
  })
  
  if (originalSelection) {
    canvas.setActiveObject(originalSelection)
  }
  
  return dataURL
}

export function downloadScreenshot(dataURL, filename = 'circuit.png') {
  if (!dataURL) return false
  
  const link = document.createElement('a')
  link.download = filename
  link.href = dataURL
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  
  return true
}

export function refreshElementOnCanvas(canvas, elementId) {
  const element = findElementOnCanvas(canvas, elementId)
  if (!element) return
  
  const elementData = element.elementData
  if (!elementData) return
  
  const objects = canvas.getObjects()
  const index = objects.indexOf(element)
  
  if (index === -1) return
  
  canvas.remove(element)
  
  const newGroup = createElementGroup(elementData)
  if (newGroup) {
    newGroup.left = element.left
    newGroup.top = element.top
    newGroup.angle = element.angle || 0
    
    canvas.insertAt(newGroup, index)
    elementsMap.set(elementId, elementData)
    
    updateConnectedWires(canvas, elementId)
  }
}
