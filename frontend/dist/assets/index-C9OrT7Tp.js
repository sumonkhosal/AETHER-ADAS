var Xv=Object.defineProperty;var Yv=(s,e,t)=>e in s?Xv(s,e,{enumerable:!0,configurable:!0,writable:!0,value:t}):s[e]=t;var xr=(s,e,t)=>Yv(s,typeof e!="symbol"?e+"":e,t);(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))r(a);new MutationObserver(a=>{for(const l of a)if(l.type==="childList")for(const u of l.addedNodes)u.tagName==="LINK"&&u.rel==="modulepreload"&&r(u)}).observe(document,{childList:!0,subtree:!0});function t(a){const l={};return a.integrity&&(l.integrity=a.integrity),a.referrerPolicy&&(l.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?l.credentials="include":a.crossOrigin==="anonymous"?l.credentials="omit":l.credentials="same-origin",l}function r(a){if(a.ep)return;a.ep=!0;const l=t(a);fetch(a.href,l)}})();function S0(s){return s&&s.__esModule&&Object.prototype.hasOwnProperty.call(s,"default")?s.default:s}var Fu={exports:{}},Go={},ku={exports:{}},xt={};/**
 * @license React
 * react.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var Jp;function $v(){if(Jp)return xt;Jp=1;var s=Symbol.for("react.element"),e=Symbol.for("react.portal"),t=Symbol.for("react.fragment"),r=Symbol.for("react.strict_mode"),a=Symbol.for("react.profiler"),l=Symbol.for("react.provider"),u=Symbol.for("react.context"),d=Symbol.for("react.forward_ref"),h=Symbol.for("react.suspense"),p=Symbol.for("react.memo"),g=Symbol.for("react.lazy"),x=Symbol.iterator;function _(z){return z===null||typeof z!="object"?null:(z=x&&z[x]||z["@@iterator"],typeof z=="function"?z:null)}var S={isMounted:function(){return!1},enqueueForceUpdate:function(){},enqueueReplaceState:function(){},enqueueSetState:function(){}},E=Object.assign,w={};function y(z,oe,Ne){this.props=z,this.context=oe,this.refs=w,this.updater=Ne||S}y.prototype.isReactComponent={},y.prototype.setState=function(z,oe){if(typeof z!="object"&&typeof z!="function"&&z!=null)throw Error("setState(...): takes an object of state variables to update or a function which returns an object of state variables.");this.updater.enqueueSetState(this,z,oe,"setState")},y.prototype.forceUpdate=function(z){this.updater.enqueueForceUpdate(this,z,"forceUpdate")};function v(){}v.prototype=y.prototype;function P(z,oe,Ne){this.props=z,this.context=oe,this.refs=w,this.updater=Ne||S}var D=P.prototype=new v;D.constructor=P,E(D,y.prototype),D.isPureReactComponent=!0;var R=Array.isArray,F=Object.prototype.hasOwnProperty,I={current:null},k={key:!0,ref:!0,__self:!0,__source:!0};function j(z,oe,Ne){var ne,fe={},Me=null,xe=null;if(oe!=null)for(ne in oe.ref!==void 0&&(xe=oe.ref),oe.key!==void 0&&(Me=""+oe.key),oe)F.call(oe,ne)&&!k.hasOwnProperty(ne)&&(fe[ne]=oe[ne]);var Re=arguments.length-2;if(Re===1)fe.children=Ne;else if(1<Re){for(var Oe=Array(Re),et=0;et<Re;et++)Oe[et]=arguments[et+2];fe.children=Oe}if(z&&z.defaultProps)for(ne in Re=z.defaultProps,Re)fe[ne]===void 0&&(fe[ne]=Re[ne]);return{$$typeof:s,type:z,key:Me,ref:xe,props:fe,_owner:I.current}}function N(z,oe){return{$$typeof:s,type:z.type,key:oe,ref:z.ref,props:z.props,_owner:z._owner}}function A(z){return typeof z=="object"&&z!==null&&z.$$typeof===s}function V(z){var oe={"=":"=0",":":"=2"};return"$"+z.replace(/[=:]/g,function(Ne){return oe[Ne]})}var B=/\/+/g;function Y(z,oe){return typeof z=="object"&&z!==null&&z.key!=null?V(""+z.key):oe.toString(36)}function ee(z,oe,Ne,ne,fe){var Me=typeof z;(Me==="undefined"||Me==="boolean")&&(z=null);var xe=!1;if(z===null)xe=!0;else switch(Me){case"string":case"number":xe=!0;break;case"object":switch(z.$$typeof){case s:case e:xe=!0}}if(xe)return xe=z,fe=fe(xe),z=ne===""?"."+Y(xe,0):ne,R(fe)?(Ne="",z!=null&&(Ne=z.replace(B,"$&/")+"/"),ee(fe,oe,Ne,"",function(et){return et})):fe!=null&&(A(fe)&&(fe=N(fe,Ne+(!fe.key||xe&&xe.key===fe.key?"":(""+fe.key).replace(B,"$&/")+"/")+z)),oe.push(fe)),1;if(xe=0,ne=ne===""?".":ne+":",R(z))for(var Re=0;Re<z.length;Re++){Me=z[Re];var Oe=ne+Y(Me,Re);xe+=ee(Me,oe,Ne,Oe,fe)}else if(Oe=_(z),typeof Oe=="function")for(z=Oe.call(z),Re=0;!(Me=z.next()).done;)Me=Me.value,Oe=ne+Y(Me,Re++),xe+=ee(Me,oe,Ne,Oe,fe);else if(Me==="object")throw oe=String(z),Error("Objects are not valid as a React child (found: "+(oe==="[object Object]"?"object with keys {"+Object.keys(z).join(", ")+"}":oe)+"). If you meant to render a collection of children, use an array instead.");return xe}function ce(z,oe,Ne){if(z==null)return z;var ne=[],fe=0;return ee(z,ne,"","",function(Me){return oe.call(Ne,Me,fe++)}),ne}function W(z){if(z._status===-1){var oe=z._result;oe=oe(),oe.then(function(Ne){(z._status===0||z._status===-1)&&(z._status=1,z._result=Ne)},function(Ne){(z._status===0||z._status===-1)&&(z._status=2,z._result=Ne)}),z._status===-1&&(z._status=0,z._result=oe)}if(z._status===1)return z._result.default;throw z._result}var J={current:null},O={transition:null},ae={ReactCurrentDispatcher:J,ReactCurrentBatchConfig:O,ReactCurrentOwner:I};function se(){throw Error("act(...) is not supported in production builds of React.")}return xt.Children={map:ce,forEach:function(z,oe,Ne){ce(z,function(){oe.apply(this,arguments)},Ne)},count:function(z){var oe=0;return ce(z,function(){oe++}),oe},toArray:function(z){return ce(z,function(oe){return oe})||[]},only:function(z){if(!A(z))throw Error("React.Children.only expected to receive a single React element child.");return z}},xt.Component=y,xt.Fragment=t,xt.Profiler=a,xt.PureComponent=P,xt.StrictMode=r,xt.Suspense=h,xt.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED=ae,xt.act=se,xt.cloneElement=function(z,oe,Ne){if(z==null)throw Error("React.cloneElement(...): The argument must be a React element, but you passed "+z+".");var ne=E({},z.props),fe=z.key,Me=z.ref,xe=z._owner;if(oe!=null){if(oe.ref!==void 0&&(Me=oe.ref,xe=I.current),oe.key!==void 0&&(fe=""+oe.key),z.type&&z.type.defaultProps)var Re=z.type.defaultProps;for(Oe in oe)F.call(oe,Oe)&&!k.hasOwnProperty(Oe)&&(ne[Oe]=oe[Oe]===void 0&&Re!==void 0?Re[Oe]:oe[Oe])}var Oe=arguments.length-2;if(Oe===1)ne.children=Ne;else if(1<Oe){Re=Array(Oe);for(var et=0;et<Oe;et++)Re[et]=arguments[et+2];ne.children=Re}return{$$typeof:s,type:z.type,key:fe,ref:Me,props:ne,_owner:xe}},xt.createContext=function(z){return z={$$typeof:u,_currentValue:z,_currentValue2:z,_threadCount:0,Provider:null,Consumer:null,_defaultValue:null,_globalName:null},z.Provider={$$typeof:l,_context:z},z.Consumer=z},xt.createElement=j,xt.createFactory=function(z){var oe=j.bind(null,z);return oe.type=z,oe},xt.createRef=function(){return{current:null}},xt.forwardRef=function(z){return{$$typeof:d,render:z}},xt.isValidElement=A,xt.lazy=function(z){return{$$typeof:g,_payload:{_status:-1,_result:z},_init:W}},xt.memo=function(z,oe){return{$$typeof:p,type:z,compare:oe===void 0?null:oe}},xt.startTransition=function(z){var oe=O.transition;O.transition={};try{z()}finally{O.transition=oe}},xt.unstable_act=se,xt.useCallback=function(z,oe){return J.current.useCallback(z,oe)},xt.useContext=function(z){return J.current.useContext(z)},xt.useDebugValue=function(){},xt.useDeferredValue=function(z){return J.current.useDeferredValue(z)},xt.useEffect=function(z,oe){return J.current.useEffect(z,oe)},xt.useId=function(){return J.current.useId()},xt.useImperativeHandle=function(z,oe,Ne){return J.current.useImperativeHandle(z,oe,Ne)},xt.useInsertionEffect=function(z,oe){return J.current.useInsertionEffect(z,oe)},xt.useLayoutEffect=function(z,oe){return J.current.useLayoutEffect(z,oe)},xt.useMemo=function(z,oe){return J.current.useMemo(z,oe)},xt.useReducer=function(z,oe,Ne){return J.current.useReducer(z,oe,Ne)},xt.useRef=function(z){return J.current.useRef(z)},xt.useState=function(z){return J.current.useState(z)},xt.useSyncExternalStore=function(z,oe,Ne){return J.current.useSyncExternalStore(z,oe,Ne)},xt.useTransition=function(){return J.current.useTransition()},xt.version="18.3.1",xt}var Qp;function ff(){return Qp||(Qp=1,ku.exports=$v()),ku.exports}/**
 * @license React
 * react-jsx-runtime.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var em;function qv(){if(em)return Go;em=1;var s=ff(),e=Symbol.for("react.element"),t=Symbol.for("react.fragment"),r=Object.prototype.hasOwnProperty,a=s.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED.ReactCurrentOwner,l={key:!0,ref:!0,__self:!0,__source:!0};function u(d,h,p){var g,x={},_=null,S=null;p!==void 0&&(_=""+p),h.key!==void 0&&(_=""+h.key),h.ref!==void 0&&(S=h.ref);for(g in h)r.call(h,g)&&!l.hasOwnProperty(g)&&(x[g]=h[g]);if(d&&d.defaultProps)for(g in h=d.defaultProps,h)x[g]===void 0&&(x[g]=h[g]);return{$$typeof:e,type:d,key:_,ref:S,props:x,_owner:a.current}}return Go.Fragment=t,Go.jsx=u,Go.jsxs=u,Go}var tm;function Kv(){return tm||(tm=1,Fu.exports=qv()),Fu.exports}var M=Kv(),$e=ff();const M0=S0($e);var dl={},Ou={exports:{}},kn={},zu={exports:{}},Bu={};/**
 * @license React
 * scheduler.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var nm;function Zv(){return nm||(nm=1,(function(s){function e(O,ae){var se=O.length;O.push(ae);e:for(;0<se;){var z=se-1>>>1,oe=O[z];if(0<a(oe,ae))O[z]=ae,O[se]=oe,se=z;else break e}}function t(O){return O.length===0?null:O[0]}function r(O){if(O.length===0)return null;var ae=O[0],se=O.pop();if(se!==ae){O[0]=se;e:for(var z=0,oe=O.length,Ne=oe>>>1;z<Ne;){var ne=2*(z+1)-1,fe=O[ne],Me=ne+1,xe=O[Me];if(0>a(fe,se))Me<oe&&0>a(xe,fe)?(O[z]=xe,O[Me]=se,z=Me):(O[z]=fe,O[ne]=se,z=ne);else if(Me<oe&&0>a(xe,se))O[z]=xe,O[Me]=se,z=Me;else break e}}return ae}function a(O,ae){var se=O.sortIndex-ae.sortIndex;return se!==0?se:O.id-ae.id}if(typeof performance=="object"&&typeof performance.now=="function"){var l=performance;s.unstable_now=function(){return l.now()}}else{var u=Date,d=u.now();s.unstable_now=function(){return u.now()-d}}var h=[],p=[],g=1,x=null,_=3,S=!1,E=!1,w=!1,y=typeof setTimeout=="function"?setTimeout:null,v=typeof clearTimeout=="function"?clearTimeout:null,P=typeof setImmediate<"u"?setImmediate:null;typeof navigator<"u"&&navigator.scheduling!==void 0&&navigator.scheduling.isInputPending!==void 0&&navigator.scheduling.isInputPending.bind(navigator.scheduling);function D(O){for(var ae=t(p);ae!==null;){if(ae.callback===null)r(p);else if(ae.startTime<=O)r(p),ae.sortIndex=ae.expirationTime,e(h,ae);else break;ae=t(p)}}function R(O){if(w=!1,D(O),!E)if(t(h)!==null)E=!0,W(F);else{var ae=t(p);ae!==null&&J(R,ae.startTime-O)}}function F(O,ae){E=!1,w&&(w=!1,v(j),j=-1),S=!0;var se=_;try{for(D(ae),x=t(h);x!==null&&(!(x.expirationTime>ae)||O&&!V());){var z=x.callback;if(typeof z=="function"){x.callback=null,_=x.priorityLevel;var oe=z(x.expirationTime<=ae);ae=s.unstable_now(),typeof oe=="function"?x.callback=oe:x===t(h)&&r(h),D(ae)}else r(h);x=t(h)}if(x!==null)var Ne=!0;else{var ne=t(p);ne!==null&&J(R,ne.startTime-ae),Ne=!1}return Ne}finally{x=null,_=se,S=!1}}var I=!1,k=null,j=-1,N=5,A=-1;function V(){return!(s.unstable_now()-A<N)}function B(){if(k!==null){var O=s.unstable_now();A=O;var ae=!0;try{ae=k(!0,O)}finally{ae?Y():(I=!1,k=null)}}else I=!1}var Y;if(typeof P=="function")Y=function(){P(B)};else if(typeof MessageChannel<"u"){var ee=new MessageChannel,ce=ee.port2;ee.port1.onmessage=B,Y=function(){ce.postMessage(null)}}else Y=function(){y(B,0)};function W(O){k=O,I||(I=!0,Y())}function J(O,ae){j=y(function(){O(s.unstable_now())},ae)}s.unstable_IdlePriority=5,s.unstable_ImmediatePriority=1,s.unstable_LowPriority=4,s.unstable_NormalPriority=3,s.unstable_Profiling=null,s.unstable_UserBlockingPriority=2,s.unstable_cancelCallback=function(O){O.callback=null},s.unstable_continueExecution=function(){E||S||(E=!0,W(F))},s.unstable_forceFrameRate=function(O){0>O||125<O?console.error("forceFrameRate takes a positive int between 0 and 125, forcing frame rates higher than 125 fps is not supported"):N=0<O?Math.floor(1e3/O):5},s.unstable_getCurrentPriorityLevel=function(){return _},s.unstable_getFirstCallbackNode=function(){return t(h)},s.unstable_next=function(O){switch(_){case 1:case 2:case 3:var ae=3;break;default:ae=_}var se=_;_=ae;try{return O()}finally{_=se}},s.unstable_pauseExecution=function(){},s.unstable_requestPaint=function(){},s.unstable_runWithPriority=function(O,ae){switch(O){case 1:case 2:case 3:case 4:case 5:break;default:O=3}var se=_;_=O;try{return ae()}finally{_=se}},s.unstable_scheduleCallback=function(O,ae,se){var z=s.unstable_now();switch(typeof se=="object"&&se!==null?(se=se.delay,se=typeof se=="number"&&0<se?z+se:z):se=z,O){case 1:var oe=-1;break;case 2:oe=250;break;case 5:oe=1073741823;break;case 4:oe=1e4;break;default:oe=5e3}return oe=se+oe,O={id:g++,callback:ae,priorityLevel:O,startTime:se,expirationTime:oe,sortIndex:-1},se>z?(O.sortIndex=se,e(p,O),t(h)===null&&O===t(p)&&(w?(v(j),j=-1):w=!0,J(R,se-z))):(O.sortIndex=oe,e(h,O),E||S||(E=!0,W(F))),O},s.unstable_shouldYield=V,s.unstable_wrapCallback=function(O){var ae=_;return function(){var se=_;_=ae;try{return O.apply(this,arguments)}finally{_=se}}}})(Bu)),Bu}var im;function Jv(){return im||(im=1,zu.exports=Zv()),zu.exports}/**
 * @license React
 * react-dom.production.min.js
 *
 * Copyright (c) Facebook, Inc. and its affiliates.
 *
 * This source code is licensed under the MIT license found in the
 * LICENSE file in the root directory of this source tree.
 */var rm;function Qv(){if(rm)return kn;rm=1;var s=ff(),e=Jv();function t(n){for(var i="https://reactjs.org/docs/error-decoder.html?invariant="+n,o=1;o<arguments.length;o++)i+="&args[]="+encodeURIComponent(arguments[o]);return"Minified React error #"+n+"; visit "+i+" for the full message or use the non-minified dev environment for full errors and additional helpful warnings."}var r=new Set,a={};function l(n,i){u(n,i),u(n+"Capture",i)}function u(n,i){for(a[n]=i,n=0;n<i.length;n++)r.add(i[n])}var d=!(typeof window>"u"||typeof window.document>"u"||typeof window.document.createElement>"u"),h=Object.prototype.hasOwnProperty,p=/^[:A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD][:A-Z_a-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02FF\u0370-\u037D\u037F-\u1FFF\u200C-\u200D\u2070-\u218F\u2C00-\u2FEF\u3001-\uD7FF\uF900-\uFDCF\uFDF0-\uFFFD\-.0-9\u00B7\u0300-\u036F\u203F-\u2040]*$/,g={},x={};function _(n){return h.call(x,n)?!0:h.call(g,n)?!1:p.test(n)?x[n]=!0:(g[n]=!0,!1)}function S(n,i,o,c){if(o!==null&&o.type===0)return!1;switch(typeof i){case"function":case"symbol":return!0;case"boolean":return c?!1:o!==null?!o.acceptsBooleans:(n=n.toLowerCase().slice(0,5),n!=="data-"&&n!=="aria-");default:return!1}}function E(n,i,o,c){if(i===null||typeof i>"u"||S(n,i,o,c))return!0;if(c)return!1;if(o!==null)switch(o.type){case 3:return!i;case 4:return i===!1;case 5:return isNaN(i);case 6:return isNaN(i)||1>i}return!1}function w(n,i,o,c,f,m,T){this.acceptsBooleans=i===2||i===3||i===4,this.attributeName=c,this.attributeNamespace=f,this.mustUseProperty=o,this.propertyName=n,this.type=i,this.sanitizeURL=m,this.removeEmptyString=T}var y={};"children dangerouslySetInnerHTML defaultValue defaultChecked innerHTML suppressContentEditableWarning suppressHydrationWarning style".split(" ").forEach(function(n){y[n]=new w(n,0,!1,n,null,!1,!1)}),[["acceptCharset","accept-charset"],["className","class"],["htmlFor","for"],["httpEquiv","http-equiv"]].forEach(function(n){var i=n[0];y[i]=new w(i,1,!1,n[1],null,!1,!1)}),["contentEditable","draggable","spellCheck","value"].forEach(function(n){y[n]=new w(n,2,!1,n.toLowerCase(),null,!1,!1)}),["autoReverse","externalResourcesRequired","focusable","preserveAlpha"].forEach(function(n){y[n]=new w(n,2,!1,n,null,!1,!1)}),"allowFullScreen async autoFocus autoPlay controls default defer disabled disablePictureInPicture disableRemotePlayback formNoValidate hidden loop noModule noValidate open playsInline readOnly required reversed scoped seamless itemScope".split(" ").forEach(function(n){y[n]=new w(n,3,!1,n.toLowerCase(),null,!1,!1)}),["checked","multiple","muted","selected"].forEach(function(n){y[n]=new w(n,3,!0,n,null,!1,!1)}),["capture","download"].forEach(function(n){y[n]=new w(n,4,!1,n,null,!1,!1)}),["cols","rows","size","span"].forEach(function(n){y[n]=new w(n,6,!1,n,null,!1,!1)}),["rowSpan","start"].forEach(function(n){y[n]=new w(n,5,!1,n.toLowerCase(),null,!1,!1)});var v=/[\-:]([a-z])/g;function P(n){return n[1].toUpperCase()}"accent-height alignment-baseline arabic-form baseline-shift cap-height clip-path clip-rule color-interpolation color-interpolation-filters color-profile color-rendering dominant-baseline enable-background fill-opacity fill-rule flood-color flood-opacity font-family font-size font-size-adjust font-stretch font-style font-variant font-weight glyph-name glyph-orientation-horizontal glyph-orientation-vertical horiz-adv-x horiz-origin-x image-rendering letter-spacing lighting-color marker-end marker-mid marker-start overline-position overline-thickness paint-order panose-1 pointer-events rendering-intent shape-rendering stop-color stop-opacity strikethrough-position strikethrough-thickness stroke-dasharray stroke-dashoffset stroke-linecap stroke-linejoin stroke-miterlimit stroke-opacity stroke-width text-anchor text-decoration text-rendering underline-position underline-thickness unicode-bidi unicode-range units-per-em v-alphabetic v-hanging v-ideographic v-mathematical vector-effect vert-adv-y vert-origin-x vert-origin-y word-spacing writing-mode xmlns:xlink x-height".split(" ").forEach(function(n){var i=n.replace(v,P);y[i]=new w(i,1,!1,n,null,!1,!1)}),"xlink:actuate xlink:arcrole xlink:role xlink:show xlink:title xlink:type".split(" ").forEach(function(n){var i=n.replace(v,P);y[i]=new w(i,1,!1,n,"http://www.w3.org/1999/xlink",!1,!1)}),["xml:base","xml:lang","xml:space"].forEach(function(n){var i=n.replace(v,P);y[i]=new w(i,1,!1,n,"http://www.w3.org/XML/1998/namespace",!1,!1)}),["tabIndex","crossOrigin"].forEach(function(n){y[n]=new w(n,1,!1,n.toLowerCase(),null,!1,!1)}),y.xlinkHref=new w("xlinkHref",1,!1,"xlink:href","http://www.w3.org/1999/xlink",!0,!1),["src","href","action","formAction"].forEach(function(n){y[n]=new w(n,1,!1,n.toLowerCase(),null,!0,!0)});function D(n,i,o,c){var f=y.hasOwnProperty(i)?y[i]:null;(f!==null?f.type!==0:c||!(2<i.length)||i[0]!=="o"&&i[0]!=="O"||i[1]!=="n"&&i[1]!=="N")&&(E(i,o,f,c)&&(o=null),c||f===null?_(i)&&(o===null?n.removeAttribute(i):n.setAttribute(i,""+o)):f.mustUseProperty?n[f.propertyName]=o===null?f.type===3?!1:"":o:(i=f.attributeName,c=f.attributeNamespace,o===null?n.removeAttribute(i):(f=f.type,o=f===3||f===4&&o===!0?"":""+o,c?n.setAttributeNS(c,i,o):n.setAttribute(i,o))))}var R=s.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED,F=Symbol.for("react.element"),I=Symbol.for("react.portal"),k=Symbol.for("react.fragment"),j=Symbol.for("react.strict_mode"),N=Symbol.for("react.profiler"),A=Symbol.for("react.provider"),V=Symbol.for("react.context"),B=Symbol.for("react.forward_ref"),Y=Symbol.for("react.suspense"),ee=Symbol.for("react.suspense_list"),ce=Symbol.for("react.memo"),W=Symbol.for("react.lazy"),J=Symbol.for("react.offscreen"),O=Symbol.iterator;function ae(n){return n===null||typeof n!="object"?null:(n=O&&n[O]||n["@@iterator"],typeof n=="function"?n:null)}var se=Object.assign,z;function oe(n){if(z===void 0)try{throw Error()}catch(o){var i=o.stack.trim().match(/\n( *(at )?)/);z=i&&i[1]||""}return`
`+z+n}var Ne=!1;function ne(n,i){if(!n||Ne)return"";Ne=!0;var o=Error.prepareStackTrace;Error.prepareStackTrace=void 0;try{if(i)if(i=function(){throw Error()},Object.defineProperty(i.prototype,"props",{set:function(){throw Error()}}),typeof Reflect=="object"&&Reflect.construct){try{Reflect.construct(i,[])}catch(le){var c=le}Reflect.construct(n,[],i)}else{try{i.call()}catch(le){c=le}n.call(i.prototype)}else{try{throw Error()}catch(le){c=le}n()}}catch(le){if(le&&c&&typeof le.stack=="string"){for(var f=le.stack.split(`
`),m=c.stack.split(`
`),T=f.length-1,U=m.length-1;1<=T&&0<=U&&f[T]!==m[U];)U--;for(;1<=T&&0<=U;T--,U--)if(f[T]!==m[U]){if(T!==1||U!==1)do if(T--,U--,0>U||f[T]!==m[U]){var G=`
`+f[T].replace(" at new "," at ");return n.displayName&&G.includes("<anonymous>")&&(G=G.replace("<anonymous>",n.displayName)),G}while(1<=T&&0<=U);break}}}finally{Ne=!1,Error.prepareStackTrace=o}return(n=n?n.displayName||n.name:"")?oe(n):""}function fe(n){switch(n.tag){case 5:return oe(n.type);case 16:return oe("Lazy");case 13:return oe("Suspense");case 19:return oe("SuspenseList");case 0:case 2:case 15:return n=ne(n.type,!1),n;case 11:return n=ne(n.type.render,!1),n;case 1:return n=ne(n.type,!0),n;default:return""}}function Me(n){if(n==null)return null;if(typeof n=="function")return n.displayName||n.name||null;if(typeof n=="string")return n;switch(n){case k:return"Fragment";case I:return"Portal";case N:return"Profiler";case j:return"StrictMode";case Y:return"Suspense";case ee:return"SuspenseList"}if(typeof n=="object")switch(n.$$typeof){case V:return(n.displayName||"Context")+".Consumer";case A:return(n._context.displayName||"Context")+".Provider";case B:var i=n.render;return n=n.displayName,n||(n=i.displayName||i.name||"",n=n!==""?"ForwardRef("+n+")":"ForwardRef"),n;case ce:return i=n.displayName||null,i!==null?i:Me(n.type)||"Memo";case W:i=n._payload,n=n._init;try{return Me(n(i))}catch{}}return null}function xe(n){var i=n.type;switch(n.tag){case 24:return"Cache";case 9:return(i.displayName||"Context")+".Consumer";case 10:return(i._context.displayName||"Context")+".Provider";case 18:return"DehydratedFragment";case 11:return n=i.render,n=n.displayName||n.name||"",i.displayName||(n!==""?"ForwardRef("+n+")":"ForwardRef");case 7:return"Fragment";case 5:return i;case 4:return"Portal";case 3:return"Root";case 6:return"Text";case 16:return Me(i);case 8:return i===j?"StrictMode":"Mode";case 22:return"Offscreen";case 12:return"Profiler";case 21:return"Scope";case 13:return"Suspense";case 19:return"SuspenseList";case 25:return"TracingMarker";case 1:case 0:case 17:case 2:case 14:case 15:if(typeof i=="function")return i.displayName||i.name||null;if(typeof i=="string")return i}return null}function Re(n){switch(typeof n){case"boolean":case"number":case"string":case"undefined":return n;case"object":return n;default:return""}}function Oe(n){var i=n.type;return(n=n.nodeName)&&n.toLowerCase()==="input"&&(i==="checkbox"||i==="radio")}function et(n){var i=Oe(n)?"checked":"value",o=Object.getOwnPropertyDescriptor(n.constructor.prototype,i),c=""+n[i];if(!n.hasOwnProperty(i)&&typeof o<"u"&&typeof o.get=="function"&&typeof o.set=="function"){var f=o.get,m=o.set;return Object.defineProperty(n,i,{configurable:!0,get:function(){return f.call(this)},set:function(T){c=""+T,m.call(this,T)}}),Object.defineProperty(n,i,{enumerable:o.enumerable}),{getValue:function(){return c},setValue:function(T){c=""+T},stopTracking:function(){n._valueTracker=null,delete n[i]}}}}function Nt(n){n._valueTracker||(n._valueTracker=et(n))}function gt(n){if(!n)return!1;var i=n._valueTracker;if(!i)return!0;var o=i.getValue(),c="";return n&&(c=Oe(n)?n.checked?"true":"false":n.value),n=c,n!==o?(i.setValue(n),!0):!1}function Lt(n){if(n=n||(typeof document<"u"?document:void 0),typeof n>"u")return null;try{return n.activeElement||n.body}catch{return n.body}}function X(n,i){var o=i.checked;return se({},i,{defaultChecked:void 0,defaultValue:void 0,value:void 0,checked:o??n._wrapperState.initialChecked})}function sn(n,i){var o=i.defaultValue==null?"":i.defaultValue,c=i.checked!=null?i.checked:i.defaultChecked;o=Re(i.value!=null?i.value:o),n._wrapperState={initialChecked:c,initialValue:o,controlled:i.type==="checkbox"||i.type==="radio"?i.checked!=null:i.value!=null}}function pt(n,i){i=i.checked,i!=null&&D(n,"checked",i,!1)}function ft(n,i){pt(n,i);var o=Re(i.value),c=i.type;if(o!=null)c==="number"?(o===0&&n.value===""||n.value!=o)&&(n.value=""+o):n.value!==""+o&&(n.value=""+o);else if(c==="submit"||c==="reset"){n.removeAttribute("value");return}i.hasOwnProperty("value")?bt(n,i.type,o):i.hasOwnProperty("defaultValue")&&bt(n,i.type,Re(i.defaultValue)),i.checked==null&&i.defaultChecked!=null&&(n.defaultChecked=!!i.defaultChecked)}function Ze(n,i,o){if(i.hasOwnProperty("value")||i.hasOwnProperty("defaultValue")){var c=i.type;if(!(c!=="submit"&&c!=="reset"||i.value!==void 0&&i.value!==null))return;i=""+n._wrapperState.initialValue,o||i===n.value||(n.value=i),n.defaultValue=i}o=n.name,o!==""&&(n.name=""),n.defaultChecked=!!n._wrapperState.initialChecked,o!==""&&(n.name=o)}function bt(n,i,o){(i!=="number"||Lt(n.ownerDocument)!==n)&&(o==null?n.defaultValue=""+n._wrapperState.initialValue:n.defaultValue!==""+o&&(n.defaultValue=""+o))}var be=Array.isArray;function L(n,i,o,c){if(n=n.options,i){i={};for(var f=0;f<o.length;f++)i["$"+o[f]]=!0;for(o=0;o<n.length;o++)f=i.hasOwnProperty("$"+n[o].value),n[o].selected!==f&&(n[o].selected=f),f&&c&&(n[o].defaultSelected=!0)}else{for(o=""+Re(o),i=null,f=0;f<n.length;f++){if(n[f].value===o){n[f].selected=!0,c&&(n[f].defaultSelected=!0);return}i!==null||n[f].disabled||(i=n[f])}i!==null&&(i.selected=!0)}}function b(n,i){if(i.dangerouslySetInnerHTML!=null)throw Error(t(91));return se({},i,{value:void 0,defaultValue:void 0,children:""+n._wrapperState.initialValue})}function Z(n,i){var o=i.value;if(o==null){if(o=i.children,i=i.defaultValue,o!=null){if(i!=null)throw Error(t(92));if(be(o)){if(1<o.length)throw Error(t(93));o=o[0]}i=o}i==null&&(i=""),o=i}n._wrapperState={initialValue:Re(o)}}function pe(n,i){var o=Re(i.value),c=Re(i.defaultValue);o!=null&&(o=""+o,o!==n.value&&(n.value=o),i.defaultValue==null&&n.defaultValue!==o&&(n.defaultValue=o)),c!=null&&(n.defaultValue=""+c)}function ge(n){var i=n.textContent;i===n._wrapperState.initialValue&&i!==""&&i!==null&&(n.value=i)}function me(n){switch(n){case"svg":return"http://www.w3.org/2000/svg";case"math":return"http://www.w3.org/1998/Math/MathML";default:return"http://www.w3.org/1999/xhtml"}}function Ve(n,i){return n==null||n==="http://www.w3.org/1999/xhtml"?me(i):n==="http://www.w3.org/2000/svg"&&i==="foreignObject"?"http://www.w3.org/1999/xhtml":n}var Ae,Fe=(function(n){return typeof MSApp<"u"&&MSApp.execUnsafeLocalFunction?function(i,o,c,f){MSApp.execUnsafeLocalFunction(function(){return n(i,o,c,f)})}:n})(function(n,i){if(n.namespaceURI!=="http://www.w3.org/2000/svg"||"innerHTML"in n)n.innerHTML=i;else{for(Ae=Ae||document.createElement("div"),Ae.innerHTML="<svg>"+i.valueOf().toString()+"</svg>",i=Ae.firstChild;n.firstChild;)n.removeChild(n.firstChild);for(;i.firstChild;)n.appendChild(i.firstChild)}});function lt(n,i){if(i){var o=n.firstChild;if(o&&o===n.lastChild&&o.nodeType===3){o.nodeValue=i;return}}n.textContent=i}var ye={animationIterationCount:!0,aspectRatio:!0,borderImageOutset:!0,borderImageSlice:!0,borderImageWidth:!0,boxFlex:!0,boxFlexGroup:!0,boxOrdinalGroup:!0,columnCount:!0,columns:!0,flex:!0,flexGrow:!0,flexPositive:!0,flexShrink:!0,flexNegative:!0,flexOrder:!0,gridArea:!0,gridRow:!0,gridRowEnd:!0,gridRowSpan:!0,gridRowStart:!0,gridColumn:!0,gridColumnEnd:!0,gridColumnSpan:!0,gridColumnStart:!0,fontWeight:!0,lineClamp:!0,lineHeight:!0,opacity:!0,order:!0,orphans:!0,tabSize:!0,widows:!0,zIndex:!0,zoom:!0,fillOpacity:!0,floodOpacity:!0,stopOpacity:!0,strokeDasharray:!0,strokeDashoffset:!0,strokeMiterlimit:!0,strokeOpacity:!0,strokeWidth:!0},Ce=["Webkit","ms","Moz","O"];Object.keys(ye).forEach(function(n){Ce.forEach(function(i){i=i+n.charAt(0).toUpperCase()+n.substring(1),ye[i]=ye[n]})});function Xe(n,i,o){return i==null||typeof i=="boolean"||i===""?"":o||typeof i!="number"||i===0||ye.hasOwnProperty(n)&&ye[n]?(""+i).trim():i+"px"}function Je(n,i){n=n.style;for(var o in i)if(i.hasOwnProperty(o)){var c=o.indexOf("--")===0,f=Xe(o,i[o],c);o==="float"&&(o="cssFloat"),c?n.setProperty(o,f):n[o]=f}}var De=se({menuitem:!0},{area:!0,base:!0,br:!0,col:!0,embed:!0,hr:!0,img:!0,input:!0,keygen:!0,link:!0,meta:!0,param:!0,source:!0,track:!0,wbr:!0});function ct(n,i){if(i){if(De[n]&&(i.children!=null||i.dangerouslySetInnerHTML!=null))throw Error(t(137,n));if(i.dangerouslySetInnerHTML!=null){if(i.children!=null)throw Error(t(60));if(typeof i.dangerouslySetInnerHTML!="object"||!("__html"in i.dangerouslySetInnerHTML))throw Error(t(61))}if(i.style!=null&&typeof i.style!="object")throw Error(t(62))}}function Be(n,i){if(n.indexOf("-")===-1)return typeof i.is=="string";switch(n){case"annotation-xml":case"color-profile":case"font-face":case"font-face-src":case"font-face-uri":case"font-face-format":case"font-face-name":case"missing-glyph":return!1;default:return!0}}var ke=null;function H(n){return n=n.target||n.srcElement||window,n.correspondingUseElement&&(n=n.correspondingUseElement),n.nodeType===3?n.parentNode:n}var Ee=null,re=null,he=null;function Pe(n){if(n=Co(n)){if(typeof Ee!="function")throw Error(t(280));var i=n.stateNode;i&&(i=ba(i),Ee(n.stateNode,n.type,i))}}function Ie(n){re?he?he.push(n):he=[n]:re=n}function ut(){if(re){var n=re,i=he;if(he=re=null,Pe(n),i)for(n=0;n<i.length;n++)Pe(i[n])}}function kt(n,i){return n(i)}function Qt(){}var Et=!1;function Nn(n,i,o){if(Et)return n(i,o);Et=!0;try{return kt(n,i,o)}finally{Et=!1,(re!==null||he!==null)&&(Qt(),ut())}}function wn(n,i){var o=n.stateNode;if(o===null)return null;var c=ba(o);if(c===null)return null;o=c[i];e:switch(i){case"onClick":case"onClickCapture":case"onDoubleClick":case"onDoubleClickCapture":case"onMouseDown":case"onMouseDownCapture":case"onMouseMove":case"onMouseMoveCapture":case"onMouseUp":case"onMouseUpCapture":case"onMouseEnter":(c=!c.disabled)||(n=n.type,c=!(n==="button"||n==="input"||n==="select"||n==="textarea")),n=!c;break e;default:n=!1}if(n)return null;if(o&&typeof o!="function")throw Error(t(231,i,typeof o));return o}var ls=!1;if(d)try{var Zi={};Object.defineProperty(Zi,"passive",{get:function(){ls=!0}}),window.addEventListener("test",Zi,Zi),window.removeEventListener("test",Zi,Zi)}catch{ls=!1}function Ai(n,i,o,c,f,m,T,U,G){var le=Array.prototype.slice.call(arguments,3);try{i.apply(o,le)}catch(_e){this.onError(_e)}}var Ci=!1,Lr=null,Dr=!1,Ji=null,sa={onError:function(n){Ci=!0,Lr=n}};function cs(n,i,o,c,f,m,T,U,G){Ci=!1,Lr=null,Ai.apply(sa,arguments)}function oa(n,i,o,c,f,m,T,U,G){if(cs.apply(this,arguments),Ci){if(Ci){var le=Lr;Ci=!1,Lr=null}else throw Error(t(198));Dr||(Dr=!0,Ji=le)}}function vi(n){var i=n,o=n;if(n.alternate)for(;i.return;)i=i.return;else{n=i;do i=n,(i.flags&4098)!==0&&(o=i.return),n=i.return;while(n)}return i.tag===3?o:null}function aa(n){if(n.tag===13){var i=n.memoizedState;if(i===null&&(n=n.alternate,n!==null&&(i=n.memoizedState)),i!==null)return i.dehydrated}return null}function la(n){if(vi(n)!==n)throw Error(t(188))}function sc(n){var i=n.alternate;if(!i){if(i=vi(n),i===null)throw Error(t(188));return i!==n?null:n}for(var o=n,c=i;;){var f=o.return;if(f===null)break;var m=f.alternate;if(m===null){if(c=f.return,c!==null){o=c;continue}break}if(f.child===m.child){for(m=f.child;m;){if(m===o)return la(f),n;if(m===c)return la(f),i;m=m.sibling}throw Error(t(188))}if(o.return!==c.return)o=f,c=m;else{for(var T=!1,U=f.child;U;){if(U===o){T=!0,o=f,c=m;break}if(U===c){T=!0,c=f,o=m;break}U=U.sibling}if(!T){for(U=m.child;U;){if(U===o){T=!0,o=m,c=f;break}if(U===c){T=!0,c=m,o=f;break}U=U.sibling}if(!T)throw Error(t(189))}}if(o.alternate!==c)throw Error(t(190))}if(o.tag!==3)throw Error(t(188));return o.stateNode.current===o?n:i}function ca(n){return n=sc(n),n!==null?ua(n):null}function ua(n){if(n.tag===5||n.tag===6)return n;for(n=n.child;n!==null;){var i=ua(n);if(i!==null)return i;n=n.sibling}return null}var C=e.unstable_scheduleCallback,Q=e.unstable_cancelCallback,ue=e.unstable_shouldYield,de=e.unstable_requestPaint,$=e.unstable_now,we=e.unstable_getCurrentPriorityLevel,Le=e.unstable_ImmediatePriority,He=e.unstable_UserBlockingPriority,Ge=e.unstable_NormalPriority,st=e.unstable_LowPriority,ot=e.unstable_IdlePriority,Qe=null,dt=null;function At(n){if(dt&&typeof dt.onCommitFiberRoot=="function")try{dt.onCommitFiberRoot(Qe,n,void 0,(n.current.flags&128)===128)}catch{}}var Ct=Math.clz32?Math.clz32:tt,Bt=Math.log,Mt=Math.LN2;function tt(n){return n>>>=0,n===0?32:31-(Bt(n)/Mt|0)|0}var Wt=64,St=4194304;function dn(n){switch(n&-n){case 1:return 1;case 2:return 2;case 4:return 4;case 8:return 8;case 16:return 16;case 32:return 32;case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:return n&4194240;case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:return n&130023424;case 134217728:return 134217728;case 268435456:return 268435456;case 536870912:return 536870912;case 1073741824:return 1073741824;default:return n}}function ri(n,i){var o=n.pendingLanes;if(o===0)return 0;var c=0,f=n.suspendedLanes,m=n.pingedLanes,T=o&268435455;if(T!==0){var U=T&~f;U!==0?c=dn(U):(m&=T,m!==0&&(c=dn(m)))}else T=o&~f,T!==0?c=dn(T):m!==0&&(c=dn(m));if(c===0)return 0;if(i!==0&&i!==c&&(i&f)===0&&(f=c&-c,m=i&-i,f>=m||f===16&&(m&4194240)!==0))return i;if((c&4)!==0&&(c|=o&16),i=n.entangledLanes,i!==0)for(n=n.entanglements,i&=c;0<i;)o=31-Ct(i),f=1<<o,c|=n[o],i&=~f;return c}function Tn(n,i){switch(n){case 1:case 2:case 4:return i+250;case 8:case 16:case 32:case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:return i+5e3;case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:return-1;case 134217728:case 268435456:case 536870912:case 1073741824:return-1;default:return-1}}function Ir(n,i){for(var o=n.suspendedLanes,c=n.pingedLanes,f=n.expirationTimes,m=n.pendingLanes;0<m;){var T=31-Ct(m),U=1<<T,G=f[T];G===-1?((U&o)===0||(U&c)!==0)&&(f[T]=Tn(U,i)):G<=i&&(n.expiredLanes|=U),m&=~U}}function Dt(n){return n=n.pendingLanes&-1073741825,n!==0?n:n&1073741824?1073741824:0}function bn(){var n=Wt;return Wt<<=1,(Wt&4194240)===0&&(Wt=64),n}function pn(n){for(var i=[],o=0;31>o;o++)i.push(n);return i}function qt(n,i,o){n.pendingLanes|=i,i!==536870912&&(n.suspendedLanes=0,n.pingedLanes=0),n=n.eventTimes,i=31-Ct(i),n[i]=o}function mn(n,i){var o=n.pendingLanes&~i;n.pendingLanes=i,n.suspendedLanes=0,n.pingedLanes=0,n.expiredLanes&=i,n.mutableReadLanes&=i,n.entangledLanes&=i,i=n.entanglements;var c=n.eventTimes;for(n=n.expirationTimes;0<o;){var f=31-Ct(o),m=1<<f;i[f]=0,c[f]=-1,n[f]=-1,o&=~m}}function Ur(n,i){var o=n.entangledLanes|=i;for(n=n.entanglements;o;){var c=31-Ct(o),f=1<<c;f&i|n[c]&i&&(n[c]|=i),o&=~f}}var _t=0;function Pf(n){return n&=-n,1<n?4<n?(n&268435455)!==0?16:536870912:4:1}var Nf,oc,Lf,Df,If,ac=!1,da=[],Qi=null,er=null,tr=null,fo=new Map,ho=new Map,nr=[],pg="mousedown mouseup touchcancel touchend touchstart auxclick dblclick pointercancel pointerdown pointerup dragend dragstart drop compositionend compositionstart keydown keypress keyup input textInput copy cut paste click change contextmenu reset submit".split(" ");function Uf(n,i){switch(n){case"focusin":case"focusout":Qi=null;break;case"dragenter":case"dragleave":er=null;break;case"mouseover":case"mouseout":tr=null;break;case"pointerover":case"pointerout":fo.delete(i.pointerId);break;case"gotpointercapture":case"lostpointercapture":ho.delete(i.pointerId)}}function po(n,i,o,c,f,m){return n===null||n.nativeEvent!==m?(n={blockedOn:i,domEventName:o,eventSystemFlags:c,nativeEvent:m,targetContainers:[f]},i!==null&&(i=Co(i),i!==null&&oc(i)),n):(n.eventSystemFlags|=c,i=n.targetContainers,f!==null&&i.indexOf(f)===-1&&i.push(f),n)}function mg(n,i,o,c,f){switch(i){case"focusin":return Qi=po(Qi,n,i,o,c,f),!0;case"dragenter":return er=po(er,n,i,o,c,f),!0;case"mouseover":return tr=po(tr,n,i,o,c,f),!0;case"pointerover":var m=f.pointerId;return fo.set(m,po(fo.get(m)||null,n,i,o,c,f)),!0;case"gotpointercapture":return m=f.pointerId,ho.set(m,po(ho.get(m)||null,n,i,o,c,f)),!0}return!1}function Ff(n){var i=Fr(n.target);if(i!==null){var o=vi(i);if(o!==null){if(i=o.tag,i===13){if(i=aa(o),i!==null){n.blockedOn=i,If(n.priority,function(){Lf(o)});return}}else if(i===3&&o.stateNode.current.memoizedState.isDehydrated){n.blockedOn=o.tag===3?o.stateNode.containerInfo:null;return}}}n.blockedOn=null}function fa(n){if(n.blockedOn!==null)return!1;for(var i=n.targetContainers;0<i.length;){var o=cc(n.domEventName,n.eventSystemFlags,i[0],n.nativeEvent);if(o===null){o=n.nativeEvent;var c=new o.constructor(o.type,o);ke=c,o.target.dispatchEvent(c),ke=null}else return i=Co(o),i!==null&&oc(i),n.blockedOn=o,!1;i.shift()}return!0}function kf(n,i,o){fa(n)&&o.delete(i)}function gg(){ac=!1,Qi!==null&&fa(Qi)&&(Qi=null),er!==null&&fa(er)&&(er=null),tr!==null&&fa(tr)&&(tr=null),fo.forEach(kf),ho.forEach(kf)}function mo(n,i){n.blockedOn===i&&(n.blockedOn=null,ac||(ac=!0,e.unstable_scheduleCallback(e.unstable_NormalPriority,gg)))}function go(n){function i(f){return mo(f,n)}if(0<da.length){mo(da[0],n);for(var o=1;o<da.length;o++){var c=da[o];c.blockedOn===n&&(c.blockedOn=null)}}for(Qi!==null&&mo(Qi,n),er!==null&&mo(er,n),tr!==null&&mo(tr,n),fo.forEach(i),ho.forEach(i),o=0;o<nr.length;o++)c=nr[o],c.blockedOn===n&&(c.blockedOn=null);for(;0<nr.length&&(o=nr[0],o.blockedOn===null);)Ff(o),o.blockedOn===null&&nr.shift()}var us=R.ReactCurrentBatchConfig,ha=!0;function vg(n,i,o,c){var f=_t,m=us.transition;us.transition=null;try{_t=1,lc(n,i,o,c)}finally{_t=f,us.transition=m}}function xg(n,i,o,c){var f=_t,m=us.transition;us.transition=null;try{_t=4,lc(n,i,o,c)}finally{_t=f,us.transition=m}}function lc(n,i,o,c){if(ha){var f=cc(n,i,o,c);if(f===null)bc(n,i,c,pa,o),Uf(n,c);else if(mg(f,n,i,o,c))c.stopPropagation();else if(Uf(n,c),i&4&&-1<pg.indexOf(n)){for(;f!==null;){var m=Co(f);if(m!==null&&Nf(m),m=cc(n,i,o,c),m===null&&bc(n,i,c,pa,o),m===f)break;f=m}f!==null&&c.stopPropagation()}else bc(n,i,c,null,o)}}var pa=null;function cc(n,i,o,c){if(pa=null,n=H(c),n=Fr(n),n!==null)if(i=vi(n),i===null)n=null;else if(o=i.tag,o===13){if(n=aa(i),n!==null)return n;n=null}else if(o===3){if(i.stateNode.current.memoizedState.isDehydrated)return i.tag===3?i.stateNode.containerInfo:null;n=null}else i!==n&&(n=null);return pa=n,null}function Of(n){switch(n){case"cancel":case"click":case"close":case"contextmenu":case"copy":case"cut":case"auxclick":case"dblclick":case"dragend":case"dragstart":case"drop":case"focusin":case"focusout":case"input":case"invalid":case"keydown":case"keypress":case"keyup":case"mousedown":case"mouseup":case"paste":case"pause":case"play":case"pointercancel":case"pointerdown":case"pointerup":case"ratechange":case"reset":case"resize":case"seeked":case"submit":case"touchcancel":case"touchend":case"touchstart":case"volumechange":case"change":case"selectionchange":case"textInput":case"compositionstart":case"compositionend":case"compositionupdate":case"beforeblur":case"afterblur":case"beforeinput":case"blur":case"fullscreenchange":case"focus":case"hashchange":case"popstate":case"select":case"selectstart":return 1;case"drag":case"dragenter":case"dragexit":case"dragleave":case"dragover":case"mousemove":case"mouseout":case"mouseover":case"pointermove":case"pointerout":case"pointerover":case"scroll":case"toggle":case"touchmove":case"wheel":case"mouseenter":case"mouseleave":case"pointerenter":case"pointerleave":return 4;case"message":switch(we()){case Le:return 1;case He:return 4;case Ge:case st:return 16;case ot:return 536870912;default:return 16}default:return 16}}var ir=null,uc=null,ma=null;function zf(){if(ma)return ma;var n,i=uc,o=i.length,c,f="value"in ir?ir.value:ir.textContent,m=f.length;for(n=0;n<o&&i[n]===f[n];n++);var T=o-n;for(c=1;c<=T&&i[o-c]===f[m-c];c++);return ma=f.slice(n,1<c?1-c:void 0)}function ga(n){var i=n.keyCode;return"charCode"in n?(n=n.charCode,n===0&&i===13&&(n=13)):n=i,n===10&&(n=13),32<=n||n===13?n:0}function va(){return!0}function Bf(){return!1}function Bn(n){function i(o,c,f,m,T){this._reactName=o,this._targetInst=f,this.type=c,this.nativeEvent=m,this.target=T,this.currentTarget=null;for(var U in n)n.hasOwnProperty(U)&&(o=n[U],this[U]=o?o(m):m[U]);return this.isDefaultPrevented=(m.defaultPrevented!=null?m.defaultPrevented:m.returnValue===!1)?va:Bf,this.isPropagationStopped=Bf,this}return se(i.prototype,{preventDefault:function(){this.defaultPrevented=!0;var o=this.nativeEvent;o&&(o.preventDefault?o.preventDefault():typeof o.returnValue!="unknown"&&(o.returnValue=!1),this.isDefaultPrevented=va)},stopPropagation:function(){var o=this.nativeEvent;o&&(o.stopPropagation?o.stopPropagation():typeof o.cancelBubble!="unknown"&&(o.cancelBubble=!0),this.isPropagationStopped=va)},persist:function(){},isPersistent:va}),i}var ds={eventPhase:0,bubbles:0,cancelable:0,timeStamp:function(n){return n.timeStamp||Date.now()},defaultPrevented:0,isTrusted:0},dc=Bn(ds),vo=se({},ds,{view:0,detail:0}),_g=Bn(vo),fc,hc,xo,xa=se({},vo,{screenX:0,screenY:0,clientX:0,clientY:0,pageX:0,pageY:0,ctrlKey:0,shiftKey:0,altKey:0,metaKey:0,getModifierState:mc,button:0,buttons:0,relatedTarget:function(n){return n.relatedTarget===void 0?n.fromElement===n.srcElement?n.toElement:n.fromElement:n.relatedTarget},movementX:function(n){return"movementX"in n?n.movementX:(n!==xo&&(xo&&n.type==="mousemove"?(fc=n.screenX-xo.screenX,hc=n.screenY-xo.screenY):hc=fc=0,xo=n),fc)},movementY:function(n){return"movementY"in n?n.movementY:hc}}),Hf=Bn(xa),yg=se({},xa,{dataTransfer:0}),Sg=Bn(yg),Mg=se({},vo,{relatedTarget:0}),pc=Bn(Mg),Eg=se({},ds,{animationName:0,elapsedTime:0,pseudoElement:0}),wg=Bn(Eg),Tg=se({},ds,{clipboardData:function(n){return"clipboardData"in n?n.clipboardData:window.clipboardData}}),bg=Bn(Tg),Ag=se({},ds,{data:0}),Vf=Bn(Ag),Cg={Esc:"Escape",Spacebar:" ",Left:"ArrowLeft",Up:"ArrowUp",Right:"ArrowRight",Down:"ArrowDown",Del:"Delete",Win:"OS",Menu:"ContextMenu",Apps:"ContextMenu",Scroll:"ScrollLock",MozPrintableKey:"Unidentified"},Rg={8:"Backspace",9:"Tab",12:"Clear",13:"Enter",16:"Shift",17:"Control",18:"Alt",19:"Pause",20:"CapsLock",27:"Escape",32:" ",33:"PageUp",34:"PageDown",35:"End",36:"Home",37:"ArrowLeft",38:"ArrowUp",39:"ArrowRight",40:"ArrowDown",45:"Insert",46:"Delete",112:"F1",113:"F2",114:"F3",115:"F4",116:"F5",117:"F6",118:"F7",119:"F8",120:"F9",121:"F10",122:"F11",123:"F12",144:"NumLock",145:"ScrollLock",224:"Meta"},Pg={Alt:"altKey",Control:"ctrlKey",Meta:"metaKey",Shift:"shiftKey"};function Ng(n){var i=this.nativeEvent;return i.getModifierState?i.getModifierState(n):(n=Pg[n])?!!i[n]:!1}function mc(){return Ng}var Lg=se({},vo,{key:function(n){if(n.key){var i=Cg[n.key]||n.key;if(i!=="Unidentified")return i}return n.type==="keypress"?(n=ga(n),n===13?"Enter":String.fromCharCode(n)):n.type==="keydown"||n.type==="keyup"?Rg[n.keyCode]||"Unidentified":""},code:0,location:0,ctrlKey:0,shiftKey:0,altKey:0,metaKey:0,repeat:0,locale:0,getModifierState:mc,charCode:function(n){return n.type==="keypress"?ga(n):0},keyCode:function(n){return n.type==="keydown"||n.type==="keyup"?n.keyCode:0},which:function(n){return n.type==="keypress"?ga(n):n.type==="keydown"||n.type==="keyup"?n.keyCode:0}}),Dg=Bn(Lg),Ig=se({},xa,{pointerId:0,width:0,height:0,pressure:0,tangentialPressure:0,tiltX:0,tiltY:0,twist:0,pointerType:0,isPrimary:0}),Gf=Bn(Ig),Ug=se({},vo,{touches:0,targetTouches:0,changedTouches:0,altKey:0,metaKey:0,ctrlKey:0,shiftKey:0,getModifierState:mc}),Fg=Bn(Ug),kg=se({},ds,{propertyName:0,elapsedTime:0,pseudoElement:0}),Og=Bn(kg),zg=se({},xa,{deltaX:function(n){return"deltaX"in n?n.deltaX:"wheelDeltaX"in n?-n.wheelDeltaX:0},deltaY:function(n){return"deltaY"in n?n.deltaY:"wheelDeltaY"in n?-n.wheelDeltaY:"wheelDelta"in n?-n.wheelDelta:0},deltaZ:0,deltaMode:0}),Bg=Bn(zg),Hg=[9,13,27,32],gc=d&&"CompositionEvent"in window,_o=null;d&&"documentMode"in document&&(_o=document.documentMode);var Vg=d&&"TextEvent"in window&&!_o,jf=d&&(!gc||_o&&8<_o&&11>=_o),Wf=" ",Xf=!1;function Yf(n,i){switch(n){case"keyup":return Hg.indexOf(i.keyCode)!==-1;case"keydown":return i.keyCode!==229;case"keypress":case"mousedown":case"focusout":return!0;default:return!1}}function $f(n){return n=n.detail,typeof n=="object"&&"data"in n?n.data:null}var fs=!1;function Gg(n,i){switch(n){case"compositionend":return $f(i);case"keypress":return i.which!==32?null:(Xf=!0,Wf);case"textInput":return n=i.data,n===Wf&&Xf?null:n;default:return null}}function jg(n,i){if(fs)return n==="compositionend"||!gc&&Yf(n,i)?(n=zf(),ma=uc=ir=null,fs=!1,n):null;switch(n){case"paste":return null;case"keypress":if(!(i.ctrlKey||i.altKey||i.metaKey)||i.ctrlKey&&i.altKey){if(i.char&&1<i.char.length)return i.char;if(i.which)return String.fromCharCode(i.which)}return null;case"compositionend":return jf&&i.locale!=="ko"?null:i.data;default:return null}}var Wg={color:!0,date:!0,datetime:!0,"datetime-local":!0,email:!0,month:!0,number:!0,password:!0,range:!0,search:!0,tel:!0,text:!0,time:!0,url:!0,week:!0};function qf(n){var i=n&&n.nodeName&&n.nodeName.toLowerCase();return i==="input"?!!Wg[n.type]:i==="textarea"}function Kf(n,i,o,c){Ie(c),i=Ea(i,"onChange"),0<i.length&&(o=new dc("onChange","change",null,o,c),n.push({event:o,listeners:i}))}var yo=null,So=null;function Xg(n){ph(n,0)}function _a(n){var i=vs(n);if(gt(i))return n}function Yg(n,i){if(n==="change")return i}var Zf=!1;if(d){var vc;if(d){var xc="oninput"in document;if(!xc){var Jf=document.createElement("div");Jf.setAttribute("oninput","return;"),xc=typeof Jf.oninput=="function"}vc=xc}else vc=!1;Zf=vc&&(!document.documentMode||9<document.documentMode)}function Qf(){yo&&(yo.detachEvent("onpropertychange",eh),So=yo=null)}function eh(n){if(n.propertyName==="value"&&_a(So)){var i=[];Kf(i,So,n,H(n)),Nn(Xg,i)}}function $g(n,i,o){n==="focusin"?(Qf(),yo=i,So=o,yo.attachEvent("onpropertychange",eh)):n==="focusout"&&Qf()}function qg(n){if(n==="selectionchange"||n==="keyup"||n==="keydown")return _a(So)}function Kg(n,i){if(n==="click")return _a(i)}function Zg(n,i){if(n==="input"||n==="change")return _a(i)}function Jg(n,i){return n===i&&(n!==0||1/n===1/i)||n!==n&&i!==i}var si=typeof Object.is=="function"?Object.is:Jg;function Mo(n,i){if(si(n,i))return!0;if(typeof n!="object"||n===null||typeof i!="object"||i===null)return!1;var o=Object.keys(n),c=Object.keys(i);if(o.length!==c.length)return!1;for(c=0;c<o.length;c++){var f=o[c];if(!h.call(i,f)||!si(n[f],i[f]))return!1}return!0}function th(n){for(;n&&n.firstChild;)n=n.firstChild;return n}function nh(n,i){var o=th(n);n=0;for(var c;o;){if(o.nodeType===3){if(c=n+o.textContent.length,n<=i&&c>=i)return{node:o,offset:i-n};n=c}e:{for(;o;){if(o.nextSibling){o=o.nextSibling;break e}o=o.parentNode}o=void 0}o=th(o)}}function ih(n,i){return n&&i?n===i?!0:n&&n.nodeType===3?!1:i&&i.nodeType===3?ih(n,i.parentNode):"contains"in n?n.contains(i):n.compareDocumentPosition?!!(n.compareDocumentPosition(i)&16):!1:!1}function rh(){for(var n=window,i=Lt();i instanceof n.HTMLIFrameElement;){try{var o=typeof i.contentWindow.location.href=="string"}catch{o=!1}if(o)n=i.contentWindow;else break;i=Lt(n.document)}return i}function _c(n){var i=n&&n.nodeName&&n.nodeName.toLowerCase();return i&&(i==="input"&&(n.type==="text"||n.type==="search"||n.type==="tel"||n.type==="url"||n.type==="password")||i==="textarea"||n.contentEditable==="true")}function Qg(n){var i=rh(),o=n.focusedElem,c=n.selectionRange;if(i!==o&&o&&o.ownerDocument&&ih(o.ownerDocument.documentElement,o)){if(c!==null&&_c(o)){if(i=c.start,n=c.end,n===void 0&&(n=i),"selectionStart"in o)o.selectionStart=i,o.selectionEnd=Math.min(n,o.value.length);else if(n=(i=o.ownerDocument||document)&&i.defaultView||window,n.getSelection){n=n.getSelection();var f=o.textContent.length,m=Math.min(c.start,f);c=c.end===void 0?m:Math.min(c.end,f),!n.extend&&m>c&&(f=c,c=m,m=f),f=nh(o,m);var T=nh(o,c);f&&T&&(n.rangeCount!==1||n.anchorNode!==f.node||n.anchorOffset!==f.offset||n.focusNode!==T.node||n.focusOffset!==T.offset)&&(i=i.createRange(),i.setStart(f.node,f.offset),n.removeAllRanges(),m>c?(n.addRange(i),n.extend(T.node,T.offset)):(i.setEnd(T.node,T.offset),n.addRange(i)))}}for(i=[],n=o;n=n.parentNode;)n.nodeType===1&&i.push({element:n,left:n.scrollLeft,top:n.scrollTop});for(typeof o.focus=="function"&&o.focus(),o=0;o<i.length;o++)n=i[o],n.element.scrollLeft=n.left,n.element.scrollTop=n.top}}var ev=d&&"documentMode"in document&&11>=document.documentMode,hs=null,yc=null,Eo=null,Sc=!1;function sh(n,i,o){var c=o.window===o?o.document:o.nodeType===9?o:o.ownerDocument;Sc||hs==null||hs!==Lt(c)||(c=hs,"selectionStart"in c&&_c(c)?c={start:c.selectionStart,end:c.selectionEnd}:(c=(c.ownerDocument&&c.ownerDocument.defaultView||window).getSelection(),c={anchorNode:c.anchorNode,anchorOffset:c.anchorOffset,focusNode:c.focusNode,focusOffset:c.focusOffset}),Eo&&Mo(Eo,c)||(Eo=c,c=Ea(yc,"onSelect"),0<c.length&&(i=new dc("onSelect","select",null,i,o),n.push({event:i,listeners:c}),i.target=hs)))}function ya(n,i){var o={};return o[n.toLowerCase()]=i.toLowerCase(),o["Webkit"+n]="webkit"+i,o["Moz"+n]="moz"+i,o}var ps={animationend:ya("Animation","AnimationEnd"),animationiteration:ya("Animation","AnimationIteration"),animationstart:ya("Animation","AnimationStart"),transitionend:ya("Transition","TransitionEnd")},Mc={},oh={};d&&(oh=document.createElement("div").style,"AnimationEvent"in window||(delete ps.animationend.animation,delete ps.animationiteration.animation,delete ps.animationstart.animation),"TransitionEvent"in window||delete ps.transitionend.transition);function Sa(n){if(Mc[n])return Mc[n];if(!ps[n])return n;var i=ps[n],o;for(o in i)if(i.hasOwnProperty(o)&&o in oh)return Mc[n]=i[o];return n}var ah=Sa("animationend"),lh=Sa("animationiteration"),ch=Sa("animationstart"),uh=Sa("transitionend"),dh=new Map,fh="abort auxClick cancel canPlay canPlayThrough click close contextMenu copy cut drag dragEnd dragEnter dragExit dragLeave dragOver dragStart drop durationChange emptied encrypted ended error gotPointerCapture input invalid keyDown keyPress keyUp load loadedData loadedMetadata loadStart lostPointerCapture mouseDown mouseMove mouseOut mouseOver mouseUp paste pause play playing pointerCancel pointerDown pointerMove pointerOut pointerOver pointerUp progress rateChange reset resize seeked seeking stalled submit suspend timeUpdate touchCancel touchEnd touchStart volumeChange scroll toggle touchMove waiting wheel".split(" ");function rr(n,i){dh.set(n,i),l(i,[n])}for(var Ec=0;Ec<fh.length;Ec++){var wc=fh[Ec],tv=wc.toLowerCase(),nv=wc[0].toUpperCase()+wc.slice(1);rr(tv,"on"+nv)}rr(ah,"onAnimationEnd"),rr(lh,"onAnimationIteration"),rr(ch,"onAnimationStart"),rr("dblclick","onDoubleClick"),rr("focusin","onFocus"),rr("focusout","onBlur"),rr(uh,"onTransitionEnd"),u("onMouseEnter",["mouseout","mouseover"]),u("onMouseLeave",["mouseout","mouseover"]),u("onPointerEnter",["pointerout","pointerover"]),u("onPointerLeave",["pointerout","pointerover"]),l("onChange","change click focusin focusout input keydown keyup selectionchange".split(" ")),l("onSelect","focusout contextmenu dragend focusin keydown keyup mousedown mouseup selectionchange".split(" ")),l("onBeforeInput",["compositionend","keypress","textInput","paste"]),l("onCompositionEnd","compositionend focusout keydown keypress keyup mousedown".split(" ")),l("onCompositionStart","compositionstart focusout keydown keypress keyup mousedown".split(" ")),l("onCompositionUpdate","compositionupdate focusout keydown keypress keyup mousedown".split(" "));var wo="abort canplay canplaythrough durationchange emptied encrypted ended error loadeddata loadedmetadata loadstart pause play playing progress ratechange resize seeked seeking stalled suspend timeupdate volumechange waiting".split(" "),iv=new Set("cancel close invalid load scroll toggle".split(" ").concat(wo));function hh(n,i,o){var c=n.type||"unknown-event";n.currentTarget=o,oa(c,i,void 0,n),n.currentTarget=null}function ph(n,i){i=(i&4)!==0;for(var o=0;o<n.length;o++){var c=n[o],f=c.event;c=c.listeners;e:{var m=void 0;if(i)for(var T=c.length-1;0<=T;T--){var U=c[T],G=U.instance,le=U.currentTarget;if(U=U.listener,G!==m&&f.isPropagationStopped())break e;hh(f,U,le),m=G}else for(T=0;T<c.length;T++){if(U=c[T],G=U.instance,le=U.currentTarget,U=U.listener,G!==m&&f.isPropagationStopped())break e;hh(f,U,le),m=G}}}if(Dr)throw n=Ji,Dr=!1,Ji=null,n}function Ot(n,i){var o=i[Lc];o===void 0&&(o=i[Lc]=new Set);var c=n+"__bubble";o.has(c)||(mh(i,n,2,!1),o.add(c))}function Tc(n,i,o){var c=0;i&&(c|=4),mh(o,n,c,i)}var Ma="_reactListening"+Math.random().toString(36).slice(2);function To(n){if(!n[Ma]){n[Ma]=!0,r.forEach(function(o){o!=="selectionchange"&&(iv.has(o)||Tc(o,!1,n),Tc(o,!0,n))});var i=n.nodeType===9?n:n.ownerDocument;i===null||i[Ma]||(i[Ma]=!0,Tc("selectionchange",!1,i))}}function mh(n,i,o,c){switch(Of(i)){case 1:var f=vg;break;case 4:f=xg;break;default:f=lc}o=f.bind(null,i,o,n),f=void 0,!ls||i!=="touchstart"&&i!=="touchmove"&&i!=="wheel"||(f=!0),c?f!==void 0?n.addEventListener(i,o,{capture:!0,passive:f}):n.addEventListener(i,o,!0):f!==void 0?n.addEventListener(i,o,{passive:f}):n.addEventListener(i,o,!1)}function bc(n,i,o,c,f){var m=c;if((i&1)===0&&(i&2)===0&&c!==null)e:for(;;){if(c===null)return;var T=c.tag;if(T===3||T===4){var U=c.stateNode.containerInfo;if(U===f||U.nodeType===8&&U.parentNode===f)break;if(T===4)for(T=c.return;T!==null;){var G=T.tag;if((G===3||G===4)&&(G=T.stateNode.containerInfo,G===f||G.nodeType===8&&G.parentNode===f))return;T=T.return}for(;U!==null;){if(T=Fr(U),T===null)return;if(G=T.tag,G===5||G===6){c=m=T;continue e}U=U.parentNode}}c=c.return}Nn(function(){var le=m,_e=H(o),Se=[];e:{var ve=dh.get(n);if(ve!==void 0){var ze=dc,We=n;switch(n){case"keypress":if(ga(o)===0)break e;case"keydown":case"keyup":ze=Dg;break;case"focusin":We="focus",ze=pc;break;case"focusout":We="blur",ze=pc;break;case"beforeblur":case"afterblur":ze=pc;break;case"click":if(o.button===2)break e;case"auxclick":case"dblclick":case"mousedown":case"mousemove":case"mouseup":case"mouseout":case"mouseover":case"contextmenu":ze=Hf;break;case"drag":case"dragend":case"dragenter":case"dragexit":case"dragleave":case"dragover":case"dragstart":case"drop":ze=Sg;break;case"touchcancel":case"touchend":case"touchmove":case"touchstart":ze=Fg;break;case ah:case lh:case ch:ze=wg;break;case uh:ze=Og;break;case"scroll":ze=_g;break;case"wheel":ze=Bg;break;case"copy":case"cut":case"paste":ze=bg;break;case"gotpointercapture":case"lostpointercapture":case"pointercancel":case"pointerdown":case"pointermove":case"pointerout":case"pointerover":case"pointerup":ze=Gf}var Ye=(i&4)!==0,Kt=!Ye&&n==="scroll",te=Ye?ve!==null?ve+"Capture":null:ve;Ye=[];for(var q=le,ie;q!==null;){ie=q;var Te=ie.stateNode;if(ie.tag===5&&Te!==null&&(ie=Te,te!==null&&(Te=wn(q,te),Te!=null&&Ye.push(bo(q,Te,ie)))),Kt)break;q=q.return}0<Ye.length&&(ve=new ze(ve,We,null,o,_e),Se.push({event:ve,listeners:Ye}))}}if((i&7)===0){e:{if(ve=n==="mouseover"||n==="pointerover",ze=n==="mouseout"||n==="pointerout",ve&&o!==ke&&(We=o.relatedTarget||o.fromElement)&&(Fr(We)||We[Ri]))break e;if((ze||ve)&&(ve=_e.window===_e?_e:(ve=_e.ownerDocument)?ve.defaultView||ve.parentWindow:window,ze?(We=o.relatedTarget||o.toElement,ze=le,We=We?Fr(We):null,We!==null&&(Kt=vi(We),We!==Kt||We.tag!==5&&We.tag!==6)&&(We=null)):(ze=null,We=le),ze!==We)){if(Ye=Hf,Te="onMouseLeave",te="onMouseEnter",q="mouse",(n==="pointerout"||n==="pointerover")&&(Ye=Gf,Te="onPointerLeave",te="onPointerEnter",q="pointer"),Kt=ze==null?ve:vs(ze),ie=We==null?ve:vs(We),ve=new Ye(Te,q+"leave",ze,o,_e),ve.target=Kt,ve.relatedTarget=ie,Te=null,Fr(_e)===le&&(Ye=new Ye(te,q+"enter",We,o,_e),Ye.target=ie,Ye.relatedTarget=Kt,Te=Ye),Kt=Te,ze&&We)t:{for(Ye=ze,te=We,q=0,ie=Ye;ie;ie=ms(ie))q++;for(ie=0,Te=te;Te;Te=ms(Te))ie++;for(;0<q-ie;)Ye=ms(Ye),q--;for(;0<ie-q;)te=ms(te),ie--;for(;q--;){if(Ye===te||te!==null&&Ye===te.alternate)break t;Ye=ms(Ye),te=ms(te)}Ye=null}else Ye=null;ze!==null&&gh(Se,ve,ze,Ye,!1),We!==null&&Kt!==null&&gh(Se,Kt,We,Ye,!0)}}e:{if(ve=le?vs(le):window,ze=ve.nodeName&&ve.nodeName.toLowerCase(),ze==="select"||ze==="input"&&ve.type==="file")var qe=Yg;else if(qf(ve))if(Zf)qe=Zg;else{qe=qg;var nt=$g}else(ze=ve.nodeName)&&ze.toLowerCase()==="input"&&(ve.type==="checkbox"||ve.type==="radio")&&(qe=Kg);if(qe&&(qe=qe(n,le))){Kf(Se,qe,o,_e);break e}nt&&nt(n,ve,le),n==="focusout"&&(nt=ve._wrapperState)&&nt.controlled&&ve.type==="number"&&bt(ve,"number",ve.value)}switch(nt=le?vs(le):window,n){case"focusin":(qf(nt)||nt.contentEditable==="true")&&(hs=nt,yc=le,Eo=null);break;case"focusout":Eo=yc=hs=null;break;case"mousedown":Sc=!0;break;case"contextmenu":case"mouseup":case"dragend":Sc=!1,sh(Se,o,_e);break;case"selectionchange":if(ev)break;case"keydown":case"keyup":sh(Se,o,_e)}var it;if(gc)e:{switch(n){case"compositionstart":var at="onCompositionStart";break e;case"compositionend":at="onCompositionEnd";break e;case"compositionupdate":at="onCompositionUpdate";break e}at=void 0}else fs?Yf(n,o)&&(at="onCompositionEnd"):n==="keydown"&&o.keyCode===229&&(at="onCompositionStart");at&&(jf&&o.locale!=="ko"&&(fs||at!=="onCompositionStart"?at==="onCompositionEnd"&&fs&&(it=zf()):(ir=_e,uc="value"in ir?ir.value:ir.textContent,fs=!0)),nt=Ea(le,at),0<nt.length&&(at=new Vf(at,n,null,o,_e),Se.push({event:at,listeners:nt}),it?at.data=it:(it=$f(o),it!==null&&(at.data=it)))),(it=Vg?Gg(n,o):jg(n,o))&&(le=Ea(le,"onBeforeInput"),0<le.length&&(_e=new Vf("onBeforeInput","beforeinput",null,o,_e),Se.push({event:_e,listeners:le}),_e.data=it))}ph(Se,i)})}function bo(n,i,o){return{instance:n,listener:i,currentTarget:o}}function Ea(n,i){for(var o=i+"Capture",c=[];n!==null;){var f=n,m=f.stateNode;f.tag===5&&m!==null&&(f=m,m=wn(n,o),m!=null&&c.unshift(bo(n,m,f)),m=wn(n,i),m!=null&&c.push(bo(n,m,f))),n=n.return}return c}function ms(n){if(n===null)return null;do n=n.return;while(n&&n.tag!==5);return n||null}function gh(n,i,o,c,f){for(var m=i._reactName,T=[];o!==null&&o!==c;){var U=o,G=U.alternate,le=U.stateNode;if(G!==null&&G===c)break;U.tag===5&&le!==null&&(U=le,f?(G=wn(o,m),G!=null&&T.unshift(bo(o,G,U))):f||(G=wn(o,m),G!=null&&T.push(bo(o,G,U)))),o=o.return}T.length!==0&&n.push({event:i,listeners:T})}var rv=/\r\n?/g,sv=/\u0000|\uFFFD/g;function vh(n){return(typeof n=="string"?n:""+n).replace(rv,`
`).replace(sv,"")}function wa(n,i,o){if(i=vh(i),vh(n)!==i&&o)throw Error(t(425))}function Ta(){}var Ac=null,Cc=null;function Rc(n,i){return n==="textarea"||n==="noscript"||typeof i.children=="string"||typeof i.children=="number"||typeof i.dangerouslySetInnerHTML=="object"&&i.dangerouslySetInnerHTML!==null&&i.dangerouslySetInnerHTML.__html!=null}var Pc=typeof setTimeout=="function"?setTimeout:void 0,ov=typeof clearTimeout=="function"?clearTimeout:void 0,xh=typeof Promise=="function"?Promise:void 0,av=typeof queueMicrotask=="function"?queueMicrotask:typeof xh<"u"?function(n){return xh.resolve(null).then(n).catch(lv)}:Pc;function lv(n){setTimeout(function(){throw n})}function Nc(n,i){var o=i,c=0;do{var f=o.nextSibling;if(n.removeChild(o),f&&f.nodeType===8)if(o=f.data,o==="/$"){if(c===0){n.removeChild(f),go(i);return}c--}else o!=="$"&&o!=="$?"&&o!=="$!"||c++;o=f}while(o);go(i)}function sr(n){for(;n!=null;n=n.nextSibling){var i=n.nodeType;if(i===1||i===3)break;if(i===8){if(i=n.data,i==="$"||i==="$!"||i==="$?")break;if(i==="/$")return null}}return n}function _h(n){n=n.previousSibling;for(var i=0;n;){if(n.nodeType===8){var o=n.data;if(o==="$"||o==="$!"||o==="$?"){if(i===0)return n;i--}else o==="/$"&&i++}n=n.previousSibling}return null}var gs=Math.random().toString(36).slice(2),xi="__reactFiber$"+gs,Ao="__reactProps$"+gs,Ri="__reactContainer$"+gs,Lc="__reactEvents$"+gs,cv="__reactListeners$"+gs,uv="__reactHandles$"+gs;function Fr(n){var i=n[xi];if(i)return i;for(var o=n.parentNode;o;){if(i=o[Ri]||o[xi]){if(o=i.alternate,i.child!==null||o!==null&&o.child!==null)for(n=_h(n);n!==null;){if(o=n[xi])return o;n=_h(n)}return i}n=o,o=n.parentNode}return null}function Co(n){return n=n[xi]||n[Ri],!n||n.tag!==5&&n.tag!==6&&n.tag!==13&&n.tag!==3?null:n}function vs(n){if(n.tag===5||n.tag===6)return n.stateNode;throw Error(t(33))}function ba(n){return n[Ao]||null}var Dc=[],xs=-1;function or(n){return{current:n}}function zt(n){0>xs||(n.current=Dc[xs],Dc[xs]=null,xs--)}function Ut(n,i){xs++,Dc[xs]=n.current,n.current=i}var ar={},gn=or(ar),Ln=or(!1),kr=ar;function _s(n,i){var o=n.type.contextTypes;if(!o)return ar;var c=n.stateNode;if(c&&c.__reactInternalMemoizedUnmaskedChildContext===i)return c.__reactInternalMemoizedMaskedChildContext;var f={},m;for(m in o)f[m]=i[m];return c&&(n=n.stateNode,n.__reactInternalMemoizedUnmaskedChildContext=i,n.__reactInternalMemoizedMaskedChildContext=f),f}function Dn(n){return n=n.childContextTypes,n!=null}function Aa(){zt(Ln),zt(gn)}function yh(n,i,o){if(gn.current!==ar)throw Error(t(168));Ut(gn,i),Ut(Ln,o)}function Sh(n,i,o){var c=n.stateNode;if(i=i.childContextTypes,typeof c.getChildContext!="function")return o;c=c.getChildContext();for(var f in c)if(!(f in i))throw Error(t(108,xe(n)||"Unknown",f));return se({},o,c)}function Ca(n){return n=(n=n.stateNode)&&n.__reactInternalMemoizedMergedChildContext||ar,kr=gn.current,Ut(gn,n),Ut(Ln,Ln.current),!0}function Mh(n,i,o){var c=n.stateNode;if(!c)throw Error(t(169));o?(n=Sh(n,i,kr),c.__reactInternalMemoizedMergedChildContext=n,zt(Ln),zt(gn),Ut(gn,n)):zt(Ln),Ut(Ln,o)}var Pi=null,Ra=!1,Ic=!1;function Eh(n){Pi===null?Pi=[n]:Pi.push(n)}function dv(n){Ra=!0,Eh(n)}function lr(){if(!Ic&&Pi!==null){Ic=!0;var n=0,i=_t;try{var o=Pi;for(_t=1;n<o.length;n++){var c=o[n];do c=c(!0);while(c!==null)}Pi=null,Ra=!1}catch(f){throw Pi!==null&&(Pi=Pi.slice(n+1)),C(Le,lr),f}finally{_t=i,Ic=!1}}return null}var ys=[],Ss=0,Pa=null,Na=0,Yn=[],$n=0,Or=null,Ni=1,Li="";function zr(n,i){ys[Ss++]=Na,ys[Ss++]=Pa,Pa=n,Na=i}function wh(n,i,o){Yn[$n++]=Ni,Yn[$n++]=Li,Yn[$n++]=Or,Or=n;var c=Ni;n=Li;var f=32-Ct(c)-1;c&=~(1<<f),o+=1;var m=32-Ct(i)+f;if(30<m){var T=f-f%5;m=(c&(1<<T)-1).toString(32),c>>=T,f-=T,Ni=1<<32-Ct(i)+f|o<<f|c,Li=m+n}else Ni=1<<m|o<<f|c,Li=n}function Uc(n){n.return!==null&&(zr(n,1),wh(n,1,0))}function Fc(n){for(;n===Pa;)Pa=ys[--Ss],ys[Ss]=null,Na=ys[--Ss],ys[Ss]=null;for(;n===Or;)Or=Yn[--$n],Yn[$n]=null,Li=Yn[--$n],Yn[$n]=null,Ni=Yn[--$n],Yn[$n]=null}var Hn=null,Vn=null,Ht=!1,oi=null;function Th(n,i){var o=Jn(5,null,null,0);o.elementType="DELETED",o.stateNode=i,o.return=n,i=n.deletions,i===null?(n.deletions=[o],n.flags|=16):i.push(o)}function bh(n,i){switch(n.tag){case 5:var o=n.type;return i=i.nodeType!==1||o.toLowerCase()!==i.nodeName.toLowerCase()?null:i,i!==null?(n.stateNode=i,Hn=n,Vn=sr(i.firstChild),!0):!1;case 6:return i=n.pendingProps===""||i.nodeType!==3?null:i,i!==null?(n.stateNode=i,Hn=n,Vn=null,!0):!1;case 13:return i=i.nodeType!==8?null:i,i!==null?(o=Or!==null?{id:Ni,overflow:Li}:null,n.memoizedState={dehydrated:i,treeContext:o,retryLane:1073741824},o=Jn(18,null,null,0),o.stateNode=i,o.return=n,n.child=o,Hn=n,Vn=null,!0):!1;default:return!1}}function kc(n){return(n.mode&1)!==0&&(n.flags&128)===0}function Oc(n){if(Ht){var i=Vn;if(i){var o=i;if(!bh(n,i)){if(kc(n))throw Error(t(418));i=sr(o.nextSibling);var c=Hn;i&&bh(n,i)?Th(c,o):(n.flags=n.flags&-4097|2,Ht=!1,Hn=n)}}else{if(kc(n))throw Error(t(418));n.flags=n.flags&-4097|2,Ht=!1,Hn=n}}}function Ah(n){for(n=n.return;n!==null&&n.tag!==5&&n.tag!==3&&n.tag!==13;)n=n.return;Hn=n}function La(n){if(n!==Hn)return!1;if(!Ht)return Ah(n),Ht=!0,!1;var i;if((i=n.tag!==3)&&!(i=n.tag!==5)&&(i=n.type,i=i!=="head"&&i!=="body"&&!Rc(n.type,n.memoizedProps)),i&&(i=Vn)){if(kc(n))throw Ch(),Error(t(418));for(;i;)Th(n,i),i=sr(i.nextSibling)}if(Ah(n),n.tag===13){if(n=n.memoizedState,n=n!==null?n.dehydrated:null,!n)throw Error(t(317));e:{for(n=n.nextSibling,i=0;n;){if(n.nodeType===8){var o=n.data;if(o==="/$"){if(i===0){Vn=sr(n.nextSibling);break e}i--}else o!=="$"&&o!=="$!"&&o!=="$?"||i++}n=n.nextSibling}Vn=null}}else Vn=Hn?sr(n.stateNode.nextSibling):null;return!0}function Ch(){for(var n=Vn;n;)n=sr(n.nextSibling)}function Ms(){Vn=Hn=null,Ht=!1}function zc(n){oi===null?oi=[n]:oi.push(n)}var fv=R.ReactCurrentBatchConfig;function Ro(n,i,o){if(n=o.ref,n!==null&&typeof n!="function"&&typeof n!="object"){if(o._owner){if(o=o._owner,o){if(o.tag!==1)throw Error(t(309));var c=o.stateNode}if(!c)throw Error(t(147,n));var f=c,m=""+n;return i!==null&&i.ref!==null&&typeof i.ref=="function"&&i.ref._stringRef===m?i.ref:(i=function(T){var U=f.refs;T===null?delete U[m]:U[m]=T},i._stringRef=m,i)}if(typeof n!="string")throw Error(t(284));if(!o._owner)throw Error(t(290,n))}return n}function Da(n,i){throw n=Object.prototype.toString.call(i),Error(t(31,n==="[object Object]"?"object with keys {"+Object.keys(i).join(", ")+"}":n))}function Rh(n){var i=n._init;return i(n._payload)}function Ph(n){function i(te,q){if(n){var ie=te.deletions;ie===null?(te.deletions=[q],te.flags|=16):ie.push(q)}}function o(te,q){if(!n)return null;for(;q!==null;)i(te,q),q=q.sibling;return null}function c(te,q){for(te=new Map;q!==null;)q.key!==null?te.set(q.key,q):te.set(q.index,q),q=q.sibling;return te}function f(te,q){return te=gr(te,q),te.index=0,te.sibling=null,te}function m(te,q,ie){return te.index=ie,n?(ie=te.alternate,ie!==null?(ie=ie.index,ie<q?(te.flags|=2,q):ie):(te.flags|=2,q)):(te.flags|=1048576,q)}function T(te){return n&&te.alternate===null&&(te.flags|=2),te}function U(te,q,ie,Te){return q===null||q.tag!==6?(q=Pu(ie,te.mode,Te),q.return=te,q):(q=f(q,ie),q.return=te,q)}function G(te,q,ie,Te){var qe=ie.type;return qe===k?_e(te,q,ie.props.children,Te,ie.key):q!==null&&(q.elementType===qe||typeof qe=="object"&&qe!==null&&qe.$$typeof===W&&Rh(qe)===q.type)?(Te=f(q,ie.props),Te.ref=Ro(te,q,ie),Te.return=te,Te):(Te=il(ie.type,ie.key,ie.props,null,te.mode,Te),Te.ref=Ro(te,q,ie),Te.return=te,Te)}function le(te,q,ie,Te){return q===null||q.tag!==4||q.stateNode.containerInfo!==ie.containerInfo||q.stateNode.implementation!==ie.implementation?(q=Nu(ie,te.mode,Te),q.return=te,q):(q=f(q,ie.children||[]),q.return=te,q)}function _e(te,q,ie,Te,qe){return q===null||q.tag!==7?(q=Yr(ie,te.mode,Te,qe),q.return=te,q):(q=f(q,ie),q.return=te,q)}function Se(te,q,ie){if(typeof q=="string"&&q!==""||typeof q=="number")return q=Pu(""+q,te.mode,ie),q.return=te,q;if(typeof q=="object"&&q!==null){switch(q.$$typeof){case F:return ie=il(q.type,q.key,q.props,null,te.mode,ie),ie.ref=Ro(te,null,q),ie.return=te,ie;case I:return q=Nu(q,te.mode,ie),q.return=te,q;case W:var Te=q._init;return Se(te,Te(q._payload),ie)}if(be(q)||ae(q))return q=Yr(q,te.mode,ie,null),q.return=te,q;Da(te,q)}return null}function ve(te,q,ie,Te){var qe=q!==null?q.key:null;if(typeof ie=="string"&&ie!==""||typeof ie=="number")return qe!==null?null:U(te,q,""+ie,Te);if(typeof ie=="object"&&ie!==null){switch(ie.$$typeof){case F:return ie.key===qe?G(te,q,ie,Te):null;case I:return ie.key===qe?le(te,q,ie,Te):null;case W:return qe=ie._init,ve(te,q,qe(ie._payload),Te)}if(be(ie)||ae(ie))return qe!==null?null:_e(te,q,ie,Te,null);Da(te,ie)}return null}function ze(te,q,ie,Te,qe){if(typeof Te=="string"&&Te!==""||typeof Te=="number")return te=te.get(ie)||null,U(q,te,""+Te,qe);if(typeof Te=="object"&&Te!==null){switch(Te.$$typeof){case F:return te=te.get(Te.key===null?ie:Te.key)||null,G(q,te,Te,qe);case I:return te=te.get(Te.key===null?ie:Te.key)||null,le(q,te,Te,qe);case W:var nt=Te._init;return ze(te,q,ie,nt(Te._payload),qe)}if(be(Te)||ae(Te))return te=te.get(ie)||null,_e(q,te,Te,qe,null);Da(q,Te)}return null}function We(te,q,ie,Te){for(var qe=null,nt=null,it=q,at=q=0,ln=null;it!==null&&at<ie.length;at++){it.index>at?(ln=it,it=null):ln=it.sibling;var Rt=ve(te,it,ie[at],Te);if(Rt===null){it===null&&(it=ln);break}n&&it&&Rt.alternate===null&&i(te,it),q=m(Rt,q,at),nt===null?qe=Rt:nt.sibling=Rt,nt=Rt,it=ln}if(at===ie.length)return o(te,it),Ht&&zr(te,at),qe;if(it===null){for(;at<ie.length;at++)it=Se(te,ie[at],Te),it!==null&&(q=m(it,q,at),nt===null?qe=it:nt.sibling=it,nt=it);return Ht&&zr(te,at),qe}for(it=c(te,it);at<ie.length;at++)ln=ze(it,te,at,ie[at],Te),ln!==null&&(n&&ln.alternate!==null&&it.delete(ln.key===null?at:ln.key),q=m(ln,q,at),nt===null?qe=ln:nt.sibling=ln,nt=ln);return n&&it.forEach(function(vr){return i(te,vr)}),Ht&&zr(te,at),qe}function Ye(te,q,ie,Te){var qe=ae(ie);if(typeof qe!="function")throw Error(t(150));if(ie=qe.call(ie),ie==null)throw Error(t(151));for(var nt=qe=null,it=q,at=q=0,ln=null,Rt=ie.next();it!==null&&!Rt.done;at++,Rt=ie.next()){it.index>at?(ln=it,it=null):ln=it.sibling;var vr=ve(te,it,Rt.value,Te);if(vr===null){it===null&&(it=ln);break}n&&it&&vr.alternate===null&&i(te,it),q=m(vr,q,at),nt===null?qe=vr:nt.sibling=vr,nt=vr,it=ln}if(Rt.done)return o(te,it),Ht&&zr(te,at),qe;if(it===null){for(;!Rt.done;at++,Rt=ie.next())Rt=Se(te,Rt.value,Te),Rt!==null&&(q=m(Rt,q,at),nt===null?qe=Rt:nt.sibling=Rt,nt=Rt);return Ht&&zr(te,at),qe}for(it=c(te,it);!Rt.done;at++,Rt=ie.next())Rt=ze(it,te,at,Rt.value,Te),Rt!==null&&(n&&Rt.alternate!==null&&it.delete(Rt.key===null?at:Rt.key),q=m(Rt,q,at),nt===null?qe=Rt:nt.sibling=Rt,nt=Rt);return n&&it.forEach(function(Wv){return i(te,Wv)}),Ht&&zr(te,at),qe}function Kt(te,q,ie,Te){if(typeof ie=="object"&&ie!==null&&ie.type===k&&ie.key===null&&(ie=ie.props.children),typeof ie=="object"&&ie!==null){switch(ie.$$typeof){case F:e:{for(var qe=ie.key,nt=q;nt!==null;){if(nt.key===qe){if(qe=ie.type,qe===k){if(nt.tag===7){o(te,nt.sibling),q=f(nt,ie.props.children),q.return=te,te=q;break e}}else if(nt.elementType===qe||typeof qe=="object"&&qe!==null&&qe.$$typeof===W&&Rh(qe)===nt.type){o(te,nt.sibling),q=f(nt,ie.props),q.ref=Ro(te,nt,ie),q.return=te,te=q;break e}o(te,nt);break}else i(te,nt);nt=nt.sibling}ie.type===k?(q=Yr(ie.props.children,te.mode,Te,ie.key),q.return=te,te=q):(Te=il(ie.type,ie.key,ie.props,null,te.mode,Te),Te.ref=Ro(te,q,ie),Te.return=te,te=Te)}return T(te);case I:e:{for(nt=ie.key;q!==null;){if(q.key===nt)if(q.tag===4&&q.stateNode.containerInfo===ie.containerInfo&&q.stateNode.implementation===ie.implementation){o(te,q.sibling),q=f(q,ie.children||[]),q.return=te,te=q;break e}else{o(te,q);break}else i(te,q);q=q.sibling}q=Nu(ie,te.mode,Te),q.return=te,te=q}return T(te);case W:return nt=ie._init,Kt(te,q,nt(ie._payload),Te)}if(be(ie))return We(te,q,ie,Te);if(ae(ie))return Ye(te,q,ie,Te);Da(te,ie)}return typeof ie=="string"&&ie!==""||typeof ie=="number"?(ie=""+ie,q!==null&&q.tag===6?(o(te,q.sibling),q=f(q,ie),q.return=te,te=q):(o(te,q),q=Pu(ie,te.mode,Te),q.return=te,te=q),T(te)):o(te,q)}return Kt}var Es=Ph(!0),Nh=Ph(!1),Ia=or(null),Ua=null,ws=null,Bc=null;function Hc(){Bc=ws=Ua=null}function Vc(n){var i=Ia.current;zt(Ia),n._currentValue=i}function Gc(n,i,o){for(;n!==null;){var c=n.alternate;if((n.childLanes&i)!==i?(n.childLanes|=i,c!==null&&(c.childLanes|=i)):c!==null&&(c.childLanes&i)!==i&&(c.childLanes|=i),n===o)break;n=n.return}}function Ts(n,i){Ua=n,Bc=ws=null,n=n.dependencies,n!==null&&n.firstContext!==null&&((n.lanes&i)!==0&&(In=!0),n.firstContext=null)}function qn(n){var i=n._currentValue;if(Bc!==n)if(n={context:n,memoizedValue:i,next:null},ws===null){if(Ua===null)throw Error(t(308));ws=n,Ua.dependencies={lanes:0,firstContext:n}}else ws=ws.next=n;return i}var Br=null;function jc(n){Br===null?Br=[n]:Br.push(n)}function Lh(n,i,o,c){var f=i.interleaved;return f===null?(o.next=o,jc(i)):(o.next=f.next,f.next=o),i.interleaved=o,Di(n,c)}function Di(n,i){n.lanes|=i;var o=n.alternate;for(o!==null&&(o.lanes|=i),o=n,n=n.return;n!==null;)n.childLanes|=i,o=n.alternate,o!==null&&(o.childLanes|=i),o=n,n=n.return;return o.tag===3?o.stateNode:null}var cr=!1;function Wc(n){n.updateQueue={baseState:n.memoizedState,firstBaseUpdate:null,lastBaseUpdate:null,shared:{pending:null,interleaved:null,lanes:0},effects:null}}function Dh(n,i){n=n.updateQueue,i.updateQueue===n&&(i.updateQueue={baseState:n.baseState,firstBaseUpdate:n.firstBaseUpdate,lastBaseUpdate:n.lastBaseUpdate,shared:n.shared,effects:n.effects})}function Ii(n,i){return{eventTime:n,lane:i,tag:0,payload:null,callback:null,next:null}}function ur(n,i,o){var c=n.updateQueue;if(c===null)return null;if(c=c.shared,(wt&2)!==0){var f=c.pending;return f===null?i.next=i:(i.next=f.next,f.next=i),c.pending=i,Di(n,o)}return f=c.interleaved,f===null?(i.next=i,jc(c)):(i.next=f.next,f.next=i),c.interleaved=i,Di(n,o)}function Fa(n,i,o){if(i=i.updateQueue,i!==null&&(i=i.shared,(o&4194240)!==0)){var c=i.lanes;c&=n.pendingLanes,o|=c,i.lanes=o,Ur(n,o)}}function Ih(n,i){var o=n.updateQueue,c=n.alternate;if(c!==null&&(c=c.updateQueue,o===c)){var f=null,m=null;if(o=o.firstBaseUpdate,o!==null){do{var T={eventTime:o.eventTime,lane:o.lane,tag:o.tag,payload:o.payload,callback:o.callback,next:null};m===null?f=m=T:m=m.next=T,o=o.next}while(o!==null);m===null?f=m=i:m=m.next=i}else f=m=i;o={baseState:c.baseState,firstBaseUpdate:f,lastBaseUpdate:m,shared:c.shared,effects:c.effects},n.updateQueue=o;return}n=o.lastBaseUpdate,n===null?o.firstBaseUpdate=i:n.next=i,o.lastBaseUpdate=i}function ka(n,i,o,c){var f=n.updateQueue;cr=!1;var m=f.firstBaseUpdate,T=f.lastBaseUpdate,U=f.shared.pending;if(U!==null){f.shared.pending=null;var G=U,le=G.next;G.next=null,T===null?m=le:T.next=le,T=G;var _e=n.alternate;_e!==null&&(_e=_e.updateQueue,U=_e.lastBaseUpdate,U!==T&&(U===null?_e.firstBaseUpdate=le:U.next=le,_e.lastBaseUpdate=G))}if(m!==null){var Se=f.baseState;T=0,_e=le=G=null,U=m;do{var ve=U.lane,ze=U.eventTime;if((c&ve)===ve){_e!==null&&(_e=_e.next={eventTime:ze,lane:0,tag:U.tag,payload:U.payload,callback:U.callback,next:null});e:{var We=n,Ye=U;switch(ve=i,ze=o,Ye.tag){case 1:if(We=Ye.payload,typeof We=="function"){Se=We.call(ze,Se,ve);break e}Se=We;break e;case 3:We.flags=We.flags&-65537|128;case 0:if(We=Ye.payload,ve=typeof We=="function"?We.call(ze,Se,ve):We,ve==null)break e;Se=se({},Se,ve);break e;case 2:cr=!0}}U.callback!==null&&U.lane!==0&&(n.flags|=64,ve=f.effects,ve===null?f.effects=[U]:ve.push(U))}else ze={eventTime:ze,lane:ve,tag:U.tag,payload:U.payload,callback:U.callback,next:null},_e===null?(le=_e=ze,G=Se):_e=_e.next=ze,T|=ve;if(U=U.next,U===null){if(U=f.shared.pending,U===null)break;ve=U,U=ve.next,ve.next=null,f.lastBaseUpdate=ve,f.shared.pending=null}}while(!0);if(_e===null&&(G=Se),f.baseState=G,f.firstBaseUpdate=le,f.lastBaseUpdate=_e,i=f.shared.interleaved,i!==null){f=i;do T|=f.lane,f=f.next;while(f!==i)}else m===null&&(f.shared.lanes=0);Gr|=T,n.lanes=T,n.memoizedState=Se}}function Uh(n,i,o){if(n=i.effects,i.effects=null,n!==null)for(i=0;i<n.length;i++){var c=n[i],f=c.callback;if(f!==null){if(c.callback=null,c=o,typeof f!="function")throw Error(t(191,f));f.call(c)}}}var Po={},_i=or(Po),No=or(Po),Lo=or(Po);function Hr(n){if(n===Po)throw Error(t(174));return n}function Xc(n,i){switch(Ut(Lo,i),Ut(No,n),Ut(_i,Po),n=i.nodeType,n){case 9:case 11:i=(i=i.documentElement)?i.namespaceURI:Ve(null,"");break;default:n=n===8?i.parentNode:i,i=n.namespaceURI||null,n=n.tagName,i=Ve(i,n)}zt(_i),Ut(_i,i)}function bs(){zt(_i),zt(No),zt(Lo)}function Fh(n){Hr(Lo.current);var i=Hr(_i.current),o=Ve(i,n.type);i!==o&&(Ut(No,n),Ut(_i,o))}function Yc(n){No.current===n&&(zt(_i),zt(No))}var Gt=or(0);function Oa(n){for(var i=n;i!==null;){if(i.tag===13){var o=i.memoizedState;if(o!==null&&(o=o.dehydrated,o===null||o.data==="$?"||o.data==="$!"))return i}else if(i.tag===19&&i.memoizedProps.revealOrder!==void 0){if((i.flags&128)!==0)return i}else if(i.child!==null){i.child.return=i,i=i.child;continue}if(i===n)break;for(;i.sibling===null;){if(i.return===null||i.return===n)return null;i=i.return}i.sibling.return=i.return,i=i.sibling}return null}var $c=[];function qc(){for(var n=0;n<$c.length;n++)$c[n]._workInProgressVersionPrimary=null;$c.length=0}var za=R.ReactCurrentDispatcher,Kc=R.ReactCurrentBatchConfig,Vr=0,jt=null,en=null,on=null,Ba=!1,Do=!1,Io=0,hv=0;function vn(){throw Error(t(321))}function Zc(n,i){if(i===null)return!1;for(var o=0;o<i.length&&o<n.length;o++)if(!si(n[o],i[o]))return!1;return!0}function Jc(n,i,o,c,f,m){if(Vr=m,jt=i,i.memoizedState=null,i.updateQueue=null,i.lanes=0,za.current=n===null||n.memoizedState===null?vv:xv,n=o(c,f),Do){m=0;do{if(Do=!1,Io=0,25<=m)throw Error(t(301));m+=1,on=en=null,i.updateQueue=null,za.current=_v,n=o(c,f)}while(Do)}if(za.current=Ga,i=en!==null&&en.next!==null,Vr=0,on=en=jt=null,Ba=!1,i)throw Error(t(300));return n}function Qc(){var n=Io!==0;return Io=0,n}function yi(){var n={memoizedState:null,baseState:null,baseQueue:null,queue:null,next:null};return on===null?jt.memoizedState=on=n:on=on.next=n,on}function Kn(){if(en===null){var n=jt.alternate;n=n!==null?n.memoizedState:null}else n=en.next;var i=on===null?jt.memoizedState:on.next;if(i!==null)on=i,en=n;else{if(n===null)throw Error(t(310));en=n,n={memoizedState:en.memoizedState,baseState:en.baseState,baseQueue:en.baseQueue,queue:en.queue,next:null},on===null?jt.memoizedState=on=n:on=on.next=n}return on}function Uo(n,i){return typeof i=="function"?i(n):i}function eu(n){var i=Kn(),o=i.queue;if(o===null)throw Error(t(311));o.lastRenderedReducer=n;var c=en,f=c.baseQueue,m=o.pending;if(m!==null){if(f!==null){var T=f.next;f.next=m.next,m.next=T}c.baseQueue=f=m,o.pending=null}if(f!==null){m=f.next,c=c.baseState;var U=T=null,G=null,le=m;do{var _e=le.lane;if((Vr&_e)===_e)G!==null&&(G=G.next={lane:0,action:le.action,hasEagerState:le.hasEagerState,eagerState:le.eagerState,next:null}),c=le.hasEagerState?le.eagerState:n(c,le.action);else{var Se={lane:_e,action:le.action,hasEagerState:le.hasEagerState,eagerState:le.eagerState,next:null};G===null?(U=G=Se,T=c):G=G.next=Se,jt.lanes|=_e,Gr|=_e}le=le.next}while(le!==null&&le!==m);G===null?T=c:G.next=U,si(c,i.memoizedState)||(In=!0),i.memoizedState=c,i.baseState=T,i.baseQueue=G,o.lastRenderedState=c}if(n=o.interleaved,n!==null){f=n;do m=f.lane,jt.lanes|=m,Gr|=m,f=f.next;while(f!==n)}else f===null&&(o.lanes=0);return[i.memoizedState,o.dispatch]}function tu(n){var i=Kn(),o=i.queue;if(o===null)throw Error(t(311));o.lastRenderedReducer=n;var c=o.dispatch,f=o.pending,m=i.memoizedState;if(f!==null){o.pending=null;var T=f=f.next;do m=n(m,T.action),T=T.next;while(T!==f);si(m,i.memoizedState)||(In=!0),i.memoizedState=m,i.baseQueue===null&&(i.baseState=m),o.lastRenderedState=m}return[m,c]}function kh(){}function Oh(n,i){var o=jt,c=Kn(),f=i(),m=!si(c.memoizedState,f);if(m&&(c.memoizedState=f,In=!0),c=c.queue,nu(Hh.bind(null,o,c,n),[n]),c.getSnapshot!==i||m||on!==null&&on.memoizedState.tag&1){if(o.flags|=2048,Fo(9,Bh.bind(null,o,c,f,i),void 0,null),an===null)throw Error(t(349));(Vr&30)!==0||zh(o,i,f)}return f}function zh(n,i,o){n.flags|=16384,n={getSnapshot:i,value:o},i=jt.updateQueue,i===null?(i={lastEffect:null,stores:null},jt.updateQueue=i,i.stores=[n]):(o=i.stores,o===null?i.stores=[n]:o.push(n))}function Bh(n,i,o,c){i.value=o,i.getSnapshot=c,Vh(i)&&Gh(n)}function Hh(n,i,o){return o(function(){Vh(i)&&Gh(n)})}function Vh(n){var i=n.getSnapshot;n=n.value;try{var o=i();return!si(n,o)}catch{return!0}}function Gh(n){var i=Di(n,1);i!==null&&ui(i,n,1,-1)}function jh(n){var i=yi();return typeof n=="function"&&(n=n()),i.memoizedState=i.baseState=n,n={pending:null,interleaved:null,lanes:0,dispatch:null,lastRenderedReducer:Uo,lastRenderedState:n},i.queue=n,n=n.dispatch=gv.bind(null,jt,n),[i.memoizedState,n]}function Fo(n,i,o,c){return n={tag:n,create:i,destroy:o,deps:c,next:null},i=jt.updateQueue,i===null?(i={lastEffect:null,stores:null},jt.updateQueue=i,i.lastEffect=n.next=n):(o=i.lastEffect,o===null?i.lastEffect=n.next=n:(c=o.next,o.next=n,n.next=c,i.lastEffect=n)),n}function Wh(){return Kn().memoizedState}function Ha(n,i,o,c){var f=yi();jt.flags|=n,f.memoizedState=Fo(1|i,o,void 0,c===void 0?null:c)}function Va(n,i,o,c){var f=Kn();c=c===void 0?null:c;var m=void 0;if(en!==null){var T=en.memoizedState;if(m=T.destroy,c!==null&&Zc(c,T.deps)){f.memoizedState=Fo(i,o,m,c);return}}jt.flags|=n,f.memoizedState=Fo(1|i,o,m,c)}function Xh(n,i){return Ha(8390656,8,n,i)}function nu(n,i){return Va(2048,8,n,i)}function Yh(n,i){return Va(4,2,n,i)}function $h(n,i){return Va(4,4,n,i)}function qh(n,i){if(typeof i=="function")return n=n(),i(n),function(){i(null)};if(i!=null)return n=n(),i.current=n,function(){i.current=null}}function Kh(n,i,o){return o=o!=null?o.concat([n]):null,Va(4,4,qh.bind(null,i,n),o)}function iu(){}function Zh(n,i){var o=Kn();i=i===void 0?null:i;var c=o.memoizedState;return c!==null&&i!==null&&Zc(i,c[1])?c[0]:(o.memoizedState=[n,i],n)}function Jh(n,i){var o=Kn();i=i===void 0?null:i;var c=o.memoizedState;return c!==null&&i!==null&&Zc(i,c[1])?c[0]:(n=n(),o.memoizedState=[n,i],n)}function Qh(n,i,o){return(Vr&21)===0?(n.baseState&&(n.baseState=!1,In=!0),n.memoizedState=o):(si(o,i)||(o=bn(),jt.lanes|=o,Gr|=o,n.baseState=!0),i)}function pv(n,i){var o=_t;_t=o!==0&&4>o?o:4,n(!0);var c=Kc.transition;Kc.transition={};try{n(!1),i()}finally{_t=o,Kc.transition=c}}function ep(){return Kn().memoizedState}function mv(n,i,o){var c=pr(n);if(o={lane:c,action:o,hasEagerState:!1,eagerState:null,next:null},tp(n))np(i,o);else if(o=Lh(n,i,o,c),o!==null){var f=Cn();ui(o,n,c,f),ip(o,i,c)}}function gv(n,i,o){var c=pr(n),f={lane:c,action:o,hasEagerState:!1,eagerState:null,next:null};if(tp(n))np(i,f);else{var m=n.alternate;if(n.lanes===0&&(m===null||m.lanes===0)&&(m=i.lastRenderedReducer,m!==null))try{var T=i.lastRenderedState,U=m(T,o);if(f.hasEagerState=!0,f.eagerState=U,si(U,T)){var G=i.interleaved;G===null?(f.next=f,jc(i)):(f.next=G.next,G.next=f),i.interleaved=f;return}}catch{}finally{}o=Lh(n,i,f,c),o!==null&&(f=Cn(),ui(o,n,c,f),ip(o,i,c))}}function tp(n){var i=n.alternate;return n===jt||i!==null&&i===jt}function np(n,i){Do=Ba=!0;var o=n.pending;o===null?i.next=i:(i.next=o.next,o.next=i),n.pending=i}function ip(n,i,o){if((o&4194240)!==0){var c=i.lanes;c&=n.pendingLanes,o|=c,i.lanes=o,Ur(n,o)}}var Ga={readContext:qn,useCallback:vn,useContext:vn,useEffect:vn,useImperativeHandle:vn,useInsertionEffect:vn,useLayoutEffect:vn,useMemo:vn,useReducer:vn,useRef:vn,useState:vn,useDebugValue:vn,useDeferredValue:vn,useTransition:vn,useMutableSource:vn,useSyncExternalStore:vn,useId:vn,unstable_isNewReconciler:!1},vv={readContext:qn,useCallback:function(n,i){return yi().memoizedState=[n,i===void 0?null:i],n},useContext:qn,useEffect:Xh,useImperativeHandle:function(n,i,o){return o=o!=null?o.concat([n]):null,Ha(4194308,4,qh.bind(null,i,n),o)},useLayoutEffect:function(n,i){return Ha(4194308,4,n,i)},useInsertionEffect:function(n,i){return Ha(4,2,n,i)},useMemo:function(n,i){var o=yi();return i=i===void 0?null:i,n=n(),o.memoizedState=[n,i],n},useReducer:function(n,i,o){var c=yi();return i=o!==void 0?o(i):i,c.memoizedState=c.baseState=i,n={pending:null,interleaved:null,lanes:0,dispatch:null,lastRenderedReducer:n,lastRenderedState:i},c.queue=n,n=n.dispatch=mv.bind(null,jt,n),[c.memoizedState,n]},useRef:function(n){var i=yi();return n={current:n},i.memoizedState=n},useState:jh,useDebugValue:iu,useDeferredValue:function(n){return yi().memoizedState=n},useTransition:function(){var n=jh(!1),i=n[0];return n=pv.bind(null,n[1]),yi().memoizedState=n,[i,n]},useMutableSource:function(){},useSyncExternalStore:function(n,i,o){var c=jt,f=yi();if(Ht){if(o===void 0)throw Error(t(407));o=o()}else{if(o=i(),an===null)throw Error(t(349));(Vr&30)!==0||zh(c,i,o)}f.memoizedState=o;var m={value:o,getSnapshot:i};return f.queue=m,Xh(Hh.bind(null,c,m,n),[n]),c.flags|=2048,Fo(9,Bh.bind(null,c,m,o,i),void 0,null),o},useId:function(){var n=yi(),i=an.identifierPrefix;if(Ht){var o=Li,c=Ni;o=(c&~(1<<32-Ct(c)-1)).toString(32)+o,i=":"+i+"R"+o,o=Io++,0<o&&(i+="H"+o.toString(32)),i+=":"}else o=hv++,i=":"+i+"r"+o.toString(32)+":";return n.memoizedState=i},unstable_isNewReconciler:!1},xv={readContext:qn,useCallback:Zh,useContext:qn,useEffect:nu,useImperativeHandle:Kh,useInsertionEffect:Yh,useLayoutEffect:$h,useMemo:Jh,useReducer:eu,useRef:Wh,useState:function(){return eu(Uo)},useDebugValue:iu,useDeferredValue:function(n){var i=Kn();return Qh(i,en.memoizedState,n)},useTransition:function(){var n=eu(Uo)[0],i=Kn().memoizedState;return[n,i]},useMutableSource:kh,useSyncExternalStore:Oh,useId:ep,unstable_isNewReconciler:!1},_v={readContext:qn,useCallback:Zh,useContext:qn,useEffect:nu,useImperativeHandle:Kh,useInsertionEffect:Yh,useLayoutEffect:$h,useMemo:Jh,useReducer:tu,useRef:Wh,useState:function(){return tu(Uo)},useDebugValue:iu,useDeferredValue:function(n){var i=Kn();return en===null?i.memoizedState=n:Qh(i,en.memoizedState,n)},useTransition:function(){var n=tu(Uo)[0],i=Kn().memoizedState;return[n,i]},useMutableSource:kh,useSyncExternalStore:Oh,useId:ep,unstable_isNewReconciler:!1};function ai(n,i){if(n&&n.defaultProps){i=se({},i),n=n.defaultProps;for(var o in n)i[o]===void 0&&(i[o]=n[o]);return i}return i}function ru(n,i,o,c){i=n.memoizedState,o=o(c,i),o=o==null?i:se({},i,o),n.memoizedState=o,n.lanes===0&&(n.updateQueue.baseState=o)}var ja={isMounted:function(n){return(n=n._reactInternals)?vi(n)===n:!1},enqueueSetState:function(n,i,o){n=n._reactInternals;var c=Cn(),f=pr(n),m=Ii(c,f);m.payload=i,o!=null&&(m.callback=o),i=ur(n,m,f),i!==null&&(ui(i,n,f,c),Fa(i,n,f))},enqueueReplaceState:function(n,i,o){n=n._reactInternals;var c=Cn(),f=pr(n),m=Ii(c,f);m.tag=1,m.payload=i,o!=null&&(m.callback=o),i=ur(n,m,f),i!==null&&(ui(i,n,f,c),Fa(i,n,f))},enqueueForceUpdate:function(n,i){n=n._reactInternals;var o=Cn(),c=pr(n),f=Ii(o,c);f.tag=2,i!=null&&(f.callback=i),i=ur(n,f,c),i!==null&&(ui(i,n,c,o),Fa(i,n,c))}};function rp(n,i,o,c,f,m,T){return n=n.stateNode,typeof n.shouldComponentUpdate=="function"?n.shouldComponentUpdate(c,m,T):i.prototype&&i.prototype.isPureReactComponent?!Mo(o,c)||!Mo(f,m):!0}function sp(n,i,o){var c=!1,f=ar,m=i.contextType;return typeof m=="object"&&m!==null?m=qn(m):(f=Dn(i)?kr:gn.current,c=i.contextTypes,m=(c=c!=null)?_s(n,f):ar),i=new i(o,m),n.memoizedState=i.state!==null&&i.state!==void 0?i.state:null,i.updater=ja,n.stateNode=i,i._reactInternals=n,c&&(n=n.stateNode,n.__reactInternalMemoizedUnmaskedChildContext=f,n.__reactInternalMemoizedMaskedChildContext=m),i}function op(n,i,o,c){n=i.state,typeof i.componentWillReceiveProps=="function"&&i.componentWillReceiveProps(o,c),typeof i.UNSAFE_componentWillReceiveProps=="function"&&i.UNSAFE_componentWillReceiveProps(o,c),i.state!==n&&ja.enqueueReplaceState(i,i.state,null)}function su(n,i,o,c){var f=n.stateNode;f.props=o,f.state=n.memoizedState,f.refs={},Wc(n);var m=i.contextType;typeof m=="object"&&m!==null?f.context=qn(m):(m=Dn(i)?kr:gn.current,f.context=_s(n,m)),f.state=n.memoizedState,m=i.getDerivedStateFromProps,typeof m=="function"&&(ru(n,i,m,o),f.state=n.memoizedState),typeof i.getDerivedStateFromProps=="function"||typeof f.getSnapshotBeforeUpdate=="function"||typeof f.UNSAFE_componentWillMount!="function"&&typeof f.componentWillMount!="function"||(i=f.state,typeof f.componentWillMount=="function"&&f.componentWillMount(),typeof f.UNSAFE_componentWillMount=="function"&&f.UNSAFE_componentWillMount(),i!==f.state&&ja.enqueueReplaceState(f,f.state,null),ka(n,o,f,c),f.state=n.memoizedState),typeof f.componentDidMount=="function"&&(n.flags|=4194308)}function As(n,i){try{var o="",c=i;do o+=fe(c),c=c.return;while(c);var f=o}catch(m){f=`
Error generating stack: `+m.message+`
`+m.stack}return{value:n,source:i,stack:f,digest:null}}function ou(n,i,o){return{value:n,source:null,stack:o??null,digest:i??null}}function au(n,i){try{console.error(i.value)}catch(o){setTimeout(function(){throw o})}}var yv=typeof WeakMap=="function"?WeakMap:Map;function ap(n,i,o){o=Ii(-1,o),o.tag=3,o.payload={element:null};var c=i.value;return o.callback=function(){Za||(Za=!0,Mu=c),au(n,i)},o}function lp(n,i,o){o=Ii(-1,o),o.tag=3;var c=n.type.getDerivedStateFromError;if(typeof c=="function"){var f=i.value;o.payload=function(){return c(f)},o.callback=function(){au(n,i)}}var m=n.stateNode;return m!==null&&typeof m.componentDidCatch=="function"&&(o.callback=function(){au(n,i),typeof c!="function"&&(fr===null?fr=new Set([this]):fr.add(this));var T=i.stack;this.componentDidCatch(i.value,{componentStack:T!==null?T:""})}),o}function cp(n,i,o){var c=n.pingCache;if(c===null){c=n.pingCache=new yv;var f=new Set;c.set(i,f)}else f=c.get(i),f===void 0&&(f=new Set,c.set(i,f));f.has(o)||(f.add(o),n=Iv.bind(null,n,i,o),i.then(n,n))}function up(n){do{var i;if((i=n.tag===13)&&(i=n.memoizedState,i=i!==null?i.dehydrated!==null:!0),i)return n;n=n.return}while(n!==null);return null}function dp(n,i,o,c,f){return(n.mode&1)===0?(n===i?n.flags|=65536:(n.flags|=128,o.flags|=131072,o.flags&=-52805,o.tag===1&&(o.alternate===null?o.tag=17:(i=Ii(-1,1),i.tag=2,ur(o,i,1))),o.lanes|=1),n):(n.flags|=65536,n.lanes=f,n)}var Sv=R.ReactCurrentOwner,In=!1;function An(n,i,o,c){i.child=n===null?Nh(i,null,o,c):Es(i,n.child,o,c)}function fp(n,i,o,c,f){o=o.render;var m=i.ref;return Ts(i,f),c=Jc(n,i,o,c,m,f),o=Qc(),n!==null&&!In?(i.updateQueue=n.updateQueue,i.flags&=-2053,n.lanes&=~f,Ui(n,i,f)):(Ht&&o&&Uc(i),i.flags|=1,An(n,i,c,f),i.child)}function hp(n,i,o,c,f){if(n===null){var m=o.type;return typeof m=="function"&&!Ru(m)&&m.defaultProps===void 0&&o.compare===null&&o.defaultProps===void 0?(i.tag=15,i.type=m,pp(n,i,m,c,f)):(n=il(o.type,null,c,i,i.mode,f),n.ref=i.ref,n.return=i,i.child=n)}if(m=n.child,(n.lanes&f)===0){var T=m.memoizedProps;if(o=o.compare,o=o!==null?o:Mo,o(T,c)&&n.ref===i.ref)return Ui(n,i,f)}return i.flags|=1,n=gr(m,c),n.ref=i.ref,n.return=i,i.child=n}function pp(n,i,o,c,f){if(n!==null){var m=n.memoizedProps;if(Mo(m,c)&&n.ref===i.ref)if(In=!1,i.pendingProps=c=m,(n.lanes&f)!==0)(n.flags&131072)!==0&&(In=!0);else return i.lanes=n.lanes,Ui(n,i,f)}return lu(n,i,o,c,f)}function mp(n,i,o){var c=i.pendingProps,f=c.children,m=n!==null?n.memoizedState:null;if(c.mode==="hidden")if((i.mode&1)===0)i.memoizedState={baseLanes:0,cachePool:null,transitions:null},Ut(Rs,Gn),Gn|=o;else{if((o&1073741824)===0)return n=m!==null?m.baseLanes|o:o,i.lanes=i.childLanes=1073741824,i.memoizedState={baseLanes:n,cachePool:null,transitions:null},i.updateQueue=null,Ut(Rs,Gn),Gn|=n,null;i.memoizedState={baseLanes:0,cachePool:null,transitions:null},c=m!==null?m.baseLanes:o,Ut(Rs,Gn),Gn|=c}else m!==null?(c=m.baseLanes|o,i.memoizedState=null):c=o,Ut(Rs,Gn),Gn|=c;return An(n,i,f,o),i.child}function gp(n,i){var o=i.ref;(n===null&&o!==null||n!==null&&n.ref!==o)&&(i.flags|=512,i.flags|=2097152)}function lu(n,i,o,c,f){var m=Dn(o)?kr:gn.current;return m=_s(i,m),Ts(i,f),o=Jc(n,i,o,c,m,f),c=Qc(),n!==null&&!In?(i.updateQueue=n.updateQueue,i.flags&=-2053,n.lanes&=~f,Ui(n,i,f)):(Ht&&c&&Uc(i),i.flags|=1,An(n,i,o,f),i.child)}function vp(n,i,o,c,f){if(Dn(o)){var m=!0;Ca(i)}else m=!1;if(Ts(i,f),i.stateNode===null)Xa(n,i),sp(i,o,c),su(i,o,c,f),c=!0;else if(n===null){var T=i.stateNode,U=i.memoizedProps;T.props=U;var G=T.context,le=o.contextType;typeof le=="object"&&le!==null?le=qn(le):(le=Dn(o)?kr:gn.current,le=_s(i,le));var _e=o.getDerivedStateFromProps,Se=typeof _e=="function"||typeof T.getSnapshotBeforeUpdate=="function";Se||typeof T.UNSAFE_componentWillReceiveProps!="function"&&typeof T.componentWillReceiveProps!="function"||(U!==c||G!==le)&&op(i,T,c,le),cr=!1;var ve=i.memoizedState;T.state=ve,ka(i,c,T,f),G=i.memoizedState,U!==c||ve!==G||Ln.current||cr?(typeof _e=="function"&&(ru(i,o,_e,c),G=i.memoizedState),(U=cr||rp(i,o,U,c,ve,G,le))?(Se||typeof T.UNSAFE_componentWillMount!="function"&&typeof T.componentWillMount!="function"||(typeof T.componentWillMount=="function"&&T.componentWillMount(),typeof T.UNSAFE_componentWillMount=="function"&&T.UNSAFE_componentWillMount()),typeof T.componentDidMount=="function"&&(i.flags|=4194308)):(typeof T.componentDidMount=="function"&&(i.flags|=4194308),i.memoizedProps=c,i.memoizedState=G),T.props=c,T.state=G,T.context=le,c=U):(typeof T.componentDidMount=="function"&&(i.flags|=4194308),c=!1)}else{T=i.stateNode,Dh(n,i),U=i.memoizedProps,le=i.type===i.elementType?U:ai(i.type,U),T.props=le,Se=i.pendingProps,ve=T.context,G=o.contextType,typeof G=="object"&&G!==null?G=qn(G):(G=Dn(o)?kr:gn.current,G=_s(i,G));var ze=o.getDerivedStateFromProps;(_e=typeof ze=="function"||typeof T.getSnapshotBeforeUpdate=="function")||typeof T.UNSAFE_componentWillReceiveProps!="function"&&typeof T.componentWillReceiveProps!="function"||(U!==Se||ve!==G)&&op(i,T,c,G),cr=!1,ve=i.memoizedState,T.state=ve,ka(i,c,T,f);var We=i.memoizedState;U!==Se||ve!==We||Ln.current||cr?(typeof ze=="function"&&(ru(i,o,ze,c),We=i.memoizedState),(le=cr||rp(i,o,le,c,ve,We,G)||!1)?(_e||typeof T.UNSAFE_componentWillUpdate!="function"&&typeof T.componentWillUpdate!="function"||(typeof T.componentWillUpdate=="function"&&T.componentWillUpdate(c,We,G),typeof T.UNSAFE_componentWillUpdate=="function"&&T.UNSAFE_componentWillUpdate(c,We,G)),typeof T.componentDidUpdate=="function"&&(i.flags|=4),typeof T.getSnapshotBeforeUpdate=="function"&&(i.flags|=1024)):(typeof T.componentDidUpdate!="function"||U===n.memoizedProps&&ve===n.memoizedState||(i.flags|=4),typeof T.getSnapshotBeforeUpdate!="function"||U===n.memoizedProps&&ve===n.memoizedState||(i.flags|=1024),i.memoizedProps=c,i.memoizedState=We),T.props=c,T.state=We,T.context=G,c=le):(typeof T.componentDidUpdate!="function"||U===n.memoizedProps&&ve===n.memoizedState||(i.flags|=4),typeof T.getSnapshotBeforeUpdate!="function"||U===n.memoizedProps&&ve===n.memoizedState||(i.flags|=1024),c=!1)}return cu(n,i,o,c,m,f)}function cu(n,i,o,c,f,m){gp(n,i);var T=(i.flags&128)!==0;if(!c&&!T)return f&&Mh(i,o,!1),Ui(n,i,m);c=i.stateNode,Sv.current=i;var U=T&&typeof o.getDerivedStateFromError!="function"?null:c.render();return i.flags|=1,n!==null&&T?(i.child=Es(i,n.child,null,m),i.child=Es(i,null,U,m)):An(n,i,U,m),i.memoizedState=c.state,f&&Mh(i,o,!0),i.child}function xp(n){var i=n.stateNode;i.pendingContext?yh(n,i.pendingContext,i.pendingContext!==i.context):i.context&&yh(n,i.context,!1),Xc(n,i.containerInfo)}function _p(n,i,o,c,f){return Ms(),zc(f),i.flags|=256,An(n,i,o,c),i.child}var uu={dehydrated:null,treeContext:null,retryLane:0};function du(n){return{baseLanes:n,cachePool:null,transitions:null}}function yp(n,i,o){var c=i.pendingProps,f=Gt.current,m=!1,T=(i.flags&128)!==0,U;if((U=T)||(U=n!==null&&n.memoizedState===null?!1:(f&2)!==0),U?(m=!0,i.flags&=-129):(n===null||n.memoizedState!==null)&&(f|=1),Ut(Gt,f&1),n===null)return Oc(i),n=i.memoizedState,n!==null&&(n=n.dehydrated,n!==null)?((i.mode&1)===0?i.lanes=1:n.data==="$!"?i.lanes=8:i.lanes=1073741824,null):(T=c.children,n=c.fallback,m?(c=i.mode,m=i.child,T={mode:"hidden",children:T},(c&1)===0&&m!==null?(m.childLanes=0,m.pendingProps=T):m=rl(T,c,0,null),n=Yr(n,c,o,null),m.return=i,n.return=i,m.sibling=n,i.child=m,i.child.memoizedState=du(o),i.memoizedState=uu,n):fu(i,T));if(f=n.memoizedState,f!==null&&(U=f.dehydrated,U!==null))return Mv(n,i,T,c,U,f,o);if(m){m=c.fallback,T=i.mode,f=n.child,U=f.sibling;var G={mode:"hidden",children:c.children};return(T&1)===0&&i.child!==f?(c=i.child,c.childLanes=0,c.pendingProps=G,i.deletions=null):(c=gr(f,G),c.subtreeFlags=f.subtreeFlags&14680064),U!==null?m=gr(U,m):(m=Yr(m,T,o,null),m.flags|=2),m.return=i,c.return=i,c.sibling=m,i.child=c,c=m,m=i.child,T=n.child.memoizedState,T=T===null?du(o):{baseLanes:T.baseLanes|o,cachePool:null,transitions:T.transitions},m.memoizedState=T,m.childLanes=n.childLanes&~o,i.memoizedState=uu,c}return m=n.child,n=m.sibling,c=gr(m,{mode:"visible",children:c.children}),(i.mode&1)===0&&(c.lanes=o),c.return=i,c.sibling=null,n!==null&&(o=i.deletions,o===null?(i.deletions=[n],i.flags|=16):o.push(n)),i.child=c,i.memoizedState=null,c}function fu(n,i){return i=rl({mode:"visible",children:i},n.mode,0,null),i.return=n,n.child=i}function Wa(n,i,o,c){return c!==null&&zc(c),Es(i,n.child,null,o),n=fu(i,i.pendingProps.children),n.flags|=2,i.memoizedState=null,n}function Mv(n,i,o,c,f,m,T){if(o)return i.flags&256?(i.flags&=-257,c=ou(Error(t(422))),Wa(n,i,T,c)):i.memoizedState!==null?(i.child=n.child,i.flags|=128,null):(m=c.fallback,f=i.mode,c=rl({mode:"visible",children:c.children},f,0,null),m=Yr(m,f,T,null),m.flags|=2,c.return=i,m.return=i,c.sibling=m,i.child=c,(i.mode&1)!==0&&Es(i,n.child,null,T),i.child.memoizedState=du(T),i.memoizedState=uu,m);if((i.mode&1)===0)return Wa(n,i,T,null);if(f.data==="$!"){if(c=f.nextSibling&&f.nextSibling.dataset,c)var U=c.dgst;return c=U,m=Error(t(419)),c=ou(m,c,void 0),Wa(n,i,T,c)}if(U=(T&n.childLanes)!==0,In||U){if(c=an,c!==null){switch(T&-T){case 4:f=2;break;case 16:f=8;break;case 64:case 128:case 256:case 512:case 1024:case 2048:case 4096:case 8192:case 16384:case 32768:case 65536:case 131072:case 262144:case 524288:case 1048576:case 2097152:case 4194304:case 8388608:case 16777216:case 33554432:case 67108864:f=32;break;case 536870912:f=268435456;break;default:f=0}f=(f&(c.suspendedLanes|T))!==0?0:f,f!==0&&f!==m.retryLane&&(m.retryLane=f,Di(n,f),ui(c,n,f,-1))}return Cu(),c=ou(Error(t(421))),Wa(n,i,T,c)}return f.data==="$?"?(i.flags|=128,i.child=n.child,i=Uv.bind(null,n),f._reactRetry=i,null):(n=m.treeContext,Vn=sr(f.nextSibling),Hn=i,Ht=!0,oi=null,n!==null&&(Yn[$n++]=Ni,Yn[$n++]=Li,Yn[$n++]=Or,Ni=n.id,Li=n.overflow,Or=i),i=fu(i,c.children),i.flags|=4096,i)}function Sp(n,i,o){n.lanes|=i;var c=n.alternate;c!==null&&(c.lanes|=i),Gc(n.return,i,o)}function hu(n,i,o,c,f){var m=n.memoizedState;m===null?n.memoizedState={isBackwards:i,rendering:null,renderingStartTime:0,last:c,tail:o,tailMode:f}:(m.isBackwards=i,m.rendering=null,m.renderingStartTime=0,m.last=c,m.tail=o,m.tailMode=f)}function Mp(n,i,o){var c=i.pendingProps,f=c.revealOrder,m=c.tail;if(An(n,i,c.children,o),c=Gt.current,(c&2)!==0)c=c&1|2,i.flags|=128;else{if(n!==null&&(n.flags&128)!==0)e:for(n=i.child;n!==null;){if(n.tag===13)n.memoizedState!==null&&Sp(n,o,i);else if(n.tag===19)Sp(n,o,i);else if(n.child!==null){n.child.return=n,n=n.child;continue}if(n===i)break e;for(;n.sibling===null;){if(n.return===null||n.return===i)break e;n=n.return}n.sibling.return=n.return,n=n.sibling}c&=1}if(Ut(Gt,c),(i.mode&1)===0)i.memoizedState=null;else switch(f){case"forwards":for(o=i.child,f=null;o!==null;)n=o.alternate,n!==null&&Oa(n)===null&&(f=o),o=o.sibling;o=f,o===null?(f=i.child,i.child=null):(f=o.sibling,o.sibling=null),hu(i,!1,f,o,m);break;case"backwards":for(o=null,f=i.child,i.child=null;f!==null;){if(n=f.alternate,n!==null&&Oa(n)===null){i.child=f;break}n=f.sibling,f.sibling=o,o=f,f=n}hu(i,!0,o,null,m);break;case"together":hu(i,!1,null,null,void 0);break;default:i.memoizedState=null}return i.child}function Xa(n,i){(i.mode&1)===0&&n!==null&&(n.alternate=null,i.alternate=null,i.flags|=2)}function Ui(n,i,o){if(n!==null&&(i.dependencies=n.dependencies),Gr|=i.lanes,(o&i.childLanes)===0)return null;if(n!==null&&i.child!==n.child)throw Error(t(153));if(i.child!==null){for(n=i.child,o=gr(n,n.pendingProps),i.child=o,o.return=i;n.sibling!==null;)n=n.sibling,o=o.sibling=gr(n,n.pendingProps),o.return=i;o.sibling=null}return i.child}function Ev(n,i,o){switch(i.tag){case 3:xp(i),Ms();break;case 5:Fh(i);break;case 1:Dn(i.type)&&Ca(i);break;case 4:Xc(i,i.stateNode.containerInfo);break;case 10:var c=i.type._context,f=i.memoizedProps.value;Ut(Ia,c._currentValue),c._currentValue=f;break;case 13:if(c=i.memoizedState,c!==null)return c.dehydrated!==null?(Ut(Gt,Gt.current&1),i.flags|=128,null):(o&i.child.childLanes)!==0?yp(n,i,o):(Ut(Gt,Gt.current&1),n=Ui(n,i,o),n!==null?n.sibling:null);Ut(Gt,Gt.current&1);break;case 19:if(c=(o&i.childLanes)!==0,(n.flags&128)!==0){if(c)return Mp(n,i,o);i.flags|=128}if(f=i.memoizedState,f!==null&&(f.rendering=null,f.tail=null,f.lastEffect=null),Ut(Gt,Gt.current),c)break;return null;case 22:case 23:return i.lanes=0,mp(n,i,o)}return Ui(n,i,o)}var Ep,pu,wp,Tp;Ep=function(n,i){for(var o=i.child;o!==null;){if(o.tag===5||o.tag===6)n.appendChild(o.stateNode);else if(o.tag!==4&&o.child!==null){o.child.return=o,o=o.child;continue}if(o===i)break;for(;o.sibling===null;){if(o.return===null||o.return===i)return;o=o.return}o.sibling.return=o.return,o=o.sibling}},pu=function(){},wp=function(n,i,o,c){var f=n.memoizedProps;if(f!==c){n=i.stateNode,Hr(_i.current);var m=null;switch(o){case"input":f=X(n,f),c=X(n,c),m=[];break;case"select":f=se({},f,{value:void 0}),c=se({},c,{value:void 0}),m=[];break;case"textarea":f=b(n,f),c=b(n,c),m=[];break;default:typeof f.onClick!="function"&&typeof c.onClick=="function"&&(n.onclick=Ta)}ct(o,c);var T;o=null;for(le in f)if(!c.hasOwnProperty(le)&&f.hasOwnProperty(le)&&f[le]!=null)if(le==="style"){var U=f[le];for(T in U)U.hasOwnProperty(T)&&(o||(o={}),o[T]="")}else le!=="dangerouslySetInnerHTML"&&le!=="children"&&le!=="suppressContentEditableWarning"&&le!=="suppressHydrationWarning"&&le!=="autoFocus"&&(a.hasOwnProperty(le)?m||(m=[]):(m=m||[]).push(le,null));for(le in c){var G=c[le];if(U=f!=null?f[le]:void 0,c.hasOwnProperty(le)&&G!==U&&(G!=null||U!=null))if(le==="style")if(U){for(T in U)!U.hasOwnProperty(T)||G&&G.hasOwnProperty(T)||(o||(o={}),o[T]="");for(T in G)G.hasOwnProperty(T)&&U[T]!==G[T]&&(o||(o={}),o[T]=G[T])}else o||(m||(m=[]),m.push(le,o)),o=G;else le==="dangerouslySetInnerHTML"?(G=G?G.__html:void 0,U=U?U.__html:void 0,G!=null&&U!==G&&(m=m||[]).push(le,G)):le==="children"?typeof G!="string"&&typeof G!="number"||(m=m||[]).push(le,""+G):le!=="suppressContentEditableWarning"&&le!=="suppressHydrationWarning"&&(a.hasOwnProperty(le)?(G!=null&&le==="onScroll"&&Ot("scroll",n),m||U===G||(m=[])):(m=m||[]).push(le,G))}o&&(m=m||[]).push("style",o);var le=m;(i.updateQueue=le)&&(i.flags|=4)}},Tp=function(n,i,o,c){o!==c&&(i.flags|=4)};function ko(n,i){if(!Ht)switch(n.tailMode){case"hidden":i=n.tail;for(var o=null;i!==null;)i.alternate!==null&&(o=i),i=i.sibling;o===null?n.tail=null:o.sibling=null;break;case"collapsed":o=n.tail;for(var c=null;o!==null;)o.alternate!==null&&(c=o),o=o.sibling;c===null?i||n.tail===null?n.tail=null:n.tail.sibling=null:c.sibling=null}}function xn(n){var i=n.alternate!==null&&n.alternate.child===n.child,o=0,c=0;if(i)for(var f=n.child;f!==null;)o|=f.lanes|f.childLanes,c|=f.subtreeFlags&14680064,c|=f.flags&14680064,f.return=n,f=f.sibling;else for(f=n.child;f!==null;)o|=f.lanes|f.childLanes,c|=f.subtreeFlags,c|=f.flags,f.return=n,f=f.sibling;return n.subtreeFlags|=c,n.childLanes=o,i}function wv(n,i,o){var c=i.pendingProps;switch(Fc(i),i.tag){case 2:case 16:case 15:case 0:case 11:case 7:case 8:case 12:case 9:case 14:return xn(i),null;case 1:return Dn(i.type)&&Aa(),xn(i),null;case 3:return c=i.stateNode,bs(),zt(Ln),zt(gn),qc(),c.pendingContext&&(c.context=c.pendingContext,c.pendingContext=null),(n===null||n.child===null)&&(La(i)?i.flags|=4:n===null||n.memoizedState.isDehydrated&&(i.flags&256)===0||(i.flags|=1024,oi!==null&&(Tu(oi),oi=null))),pu(n,i),xn(i),null;case 5:Yc(i);var f=Hr(Lo.current);if(o=i.type,n!==null&&i.stateNode!=null)wp(n,i,o,c,f),n.ref!==i.ref&&(i.flags|=512,i.flags|=2097152);else{if(!c){if(i.stateNode===null)throw Error(t(166));return xn(i),null}if(n=Hr(_i.current),La(i)){c=i.stateNode,o=i.type;var m=i.memoizedProps;switch(c[xi]=i,c[Ao]=m,n=(i.mode&1)!==0,o){case"dialog":Ot("cancel",c),Ot("close",c);break;case"iframe":case"object":case"embed":Ot("load",c);break;case"video":case"audio":for(f=0;f<wo.length;f++)Ot(wo[f],c);break;case"source":Ot("error",c);break;case"img":case"image":case"link":Ot("error",c),Ot("load",c);break;case"details":Ot("toggle",c);break;case"input":sn(c,m),Ot("invalid",c);break;case"select":c._wrapperState={wasMultiple:!!m.multiple},Ot("invalid",c);break;case"textarea":Z(c,m),Ot("invalid",c)}ct(o,m),f=null;for(var T in m)if(m.hasOwnProperty(T)){var U=m[T];T==="children"?typeof U=="string"?c.textContent!==U&&(m.suppressHydrationWarning!==!0&&wa(c.textContent,U,n),f=["children",U]):typeof U=="number"&&c.textContent!==""+U&&(m.suppressHydrationWarning!==!0&&wa(c.textContent,U,n),f=["children",""+U]):a.hasOwnProperty(T)&&U!=null&&T==="onScroll"&&Ot("scroll",c)}switch(o){case"input":Nt(c),Ze(c,m,!0);break;case"textarea":Nt(c),ge(c);break;case"select":case"option":break;default:typeof m.onClick=="function"&&(c.onclick=Ta)}c=f,i.updateQueue=c,c!==null&&(i.flags|=4)}else{T=f.nodeType===9?f:f.ownerDocument,n==="http://www.w3.org/1999/xhtml"&&(n=me(o)),n==="http://www.w3.org/1999/xhtml"?o==="script"?(n=T.createElement("div"),n.innerHTML="<script><\/script>",n=n.removeChild(n.firstChild)):typeof c.is=="string"?n=T.createElement(o,{is:c.is}):(n=T.createElement(o),o==="select"&&(T=n,c.multiple?T.multiple=!0:c.size&&(T.size=c.size))):n=T.createElementNS(n,o),n[xi]=i,n[Ao]=c,Ep(n,i,!1,!1),i.stateNode=n;e:{switch(T=Be(o,c),o){case"dialog":Ot("cancel",n),Ot("close",n),f=c;break;case"iframe":case"object":case"embed":Ot("load",n),f=c;break;case"video":case"audio":for(f=0;f<wo.length;f++)Ot(wo[f],n);f=c;break;case"source":Ot("error",n),f=c;break;case"img":case"image":case"link":Ot("error",n),Ot("load",n),f=c;break;case"details":Ot("toggle",n),f=c;break;case"input":sn(n,c),f=X(n,c),Ot("invalid",n);break;case"option":f=c;break;case"select":n._wrapperState={wasMultiple:!!c.multiple},f=se({},c,{value:void 0}),Ot("invalid",n);break;case"textarea":Z(n,c),f=b(n,c),Ot("invalid",n);break;default:f=c}ct(o,f),U=f;for(m in U)if(U.hasOwnProperty(m)){var G=U[m];m==="style"?Je(n,G):m==="dangerouslySetInnerHTML"?(G=G?G.__html:void 0,G!=null&&Fe(n,G)):m==="children"?typeof G=="string"?(o!=="textarea"||G!=="")&&lt(n,G):typeof G=="number"&&lt(n,""+G):m!=="suppressContentEditableWarning"&&m!=="suppressHydrationWarning"&&m!=="autoFocus"&&(a.hasOwnProperty(m)?G!=null&&m==="onScroll"&&Ot("scroll",n):G!=null&&D(n,m,G,T))}switch(o){case"input":Nt(n),Ze(n,c,!1);break;case"textarea":Nt(n),ge(n);break;case"option":c.value!=null&&n.setAttribute("value",""+Re(c.value));break;case"select":n.multiple=!!c.multiple,m=c.value,m!=null?L(n,!!c.multiple,m,!1):c.defaultValue!=null&&L(n,!!c.multiple,c.defaultValue,!0);break;default:typeof f.onClick=="function"&&(n.onclick=Ta)}switch(o){case"button":case"input":case"select":case"textarea":c=!!c.autoFocus;break e;case"img":c=!0;break e;default:c=!1}}c&&(i.flags|=4)}i.ref!==null&&(i.flags|=512,i.flags|=2097152)}return xn(i),null;case 6:if(n&&i.stateNode!=null)Tp(n,i,n.memoizedProps,c);else{if(typeof c!="string"&&i.stateNode===null)throw Error(t(166));if(o=Hr(Lo.current),Hr(_i.current),La(i)){if(c=i.stateNode,o=i.memoizedProps,c[xi]=i,(m=c.nodeValue!==o)&&(n=Hn,n!==null))switch(n.tag){case 3:wa(c.nodeValue,o,(n.mode&1)!==0);break;case 5:n.memoizedProps.suppressHydrationWarning!==!0&&wa(c.nodeValue,o,(n.mode&1)!==0)}m&&(i.flags|=4)}else c=(o.nodeType===9?o:o.ownerDocument).createTextNode(c),c[xi]=i,i.stateNode=c}return xn(i),null;case 13:if(zt(Gt),c=i.memoizedState,n===null||n.memoizedState!==null&&n.memoizedState.dehydrated!==null){if(Ht&&Vn!==null&&(i.mode&1)!==0&&(i.flags&128)===0)Ch(),Ms(),i.flags|=98560,m=!1;else if(m=La(i),c!==null&&c.dehydrated!==null){if(n===null){if(!m)throw Error(t(318));if(m=i.memoizedState,m=m!==null?m.dehydrated:null,!m)throw Error(t(317));m[xi]=i}else Ms(),(i.flags&128)===0&&(i.memoizedState=null),i.flags|=4;xn(i),m=!1}else oi!==null&&(Tu(oi),oi=null),m=!0;if(!m)return i.flags&65536?i:null}return(i.flags&128)!==0?(i.lanes=o,i):(c=c!==null,c!==(n!==null&&n.memoizedState!==null)&&c&&(i.child.flags|=8192,(i.mode&1)!==0&&(n===null||(Gt.current&1)!==0?tn===0&&(tn=3):Cu())),i.updateQueue!==null&&(i.flags|=4),xn(i),null);case 4:return bs(),pu(n,i),n===null&&To(i.stateNode.containerInfo),xn(i),null;case 10:return Vc(i.type._context),xn(i),null;case 17:return Dn(i.type)&&Aa(),xn(i),null;case 19:if(zt(Gt),m=i.memoizedState,m===null)return xn(i),null;if(c=(i.flags&128)!==0,T=m.rendering,T===null)if(c)ko(m,!1);else{if(tn!==0||n!==null&&(n.flags&128)!==0)for(n=i.child;n!==null;){if(T=Oa(n),T!==null){for(i.flags|=128,ko(m,!1),c=T.updateQueue,c!==null&&(i.updateQueue=c,i.flags|=4),i.subtreeFlags=0,c=o,o=i.child;o!==null;)m=o,n=c,m.flags&=14680066,T=m.alternate,T===null?(m.childLanes=0,m.lanes=n,m.child=null,m.subtreeFlags=0,m.memoizedProps=null,m.memoizedState=null,m.updateQueue=null,m.dependencies=null,m.stateNode=null):(m.childLanes=T.childLanes,m.lanes=T.lanes,m.child=T.child,m.subtreeFlags=0,m.deletions=null,m.memoizedProps=T.memoizedProps,m.memoizedState=T.memoizedState,m.updateQueue=T.updateQueue,m.type=T.type,n=T.dependencies,m.dependencies=n===null?null:{lanes:n.lanes,firstContext:n.firstContext}),o=o.sibling;return Ut(Gt,Gt.current&1|2),i.child}n=n.sibling}m.tail!==null&&$()>Ps&&(i.flags|=128,c=!0,ko(m,!1),i.lanes=4194304)}else{if(!c)if(n=Oa(T),n!==null){if(i.flags|=128,c=!0,o=n.updateQueue,o!==null&&(i.updateQueue=o,i.flags|=4),ko(m,!0),m.tail===null&&m.tailMode==="hidden"&&!T.alternate&&!Ht)return xn(i),null}else 2*$()-m.renderingStartTime>Ps&&o!==1073741824&&(i.flags|=128,c=!0,ko(m,!1),i.lanes=4194304);m.isBackwards?(T.sibling=i.child,i.child=T):(o=m.last,o!==null?o.sibling=T:i.child=T,m.last=T)}return m.tail!==null?(i=m.tail,m.rendering=i,m.tail=i.sibling,m.renderingStartTime=$(),i.sibling=null,o=Gt.current,Ut(Gt,c?o&1|2:o&1),i):(xn(i),null);case 22:case 23:return Au(),c=i.memoizedState!==null,n!==null&&n.memoizedState!==null!==c&&(i.flags|=8192),c&&(i.mode&1)!==0?(Gn&1073741824)!==0&&(xn(i),i.subtreeFlags&6&&(i.flags|=8192)):xn(i),null;case 24:return null;case 25:return null}throw Error(t(156,i.tag))}function Tv(n,i){switch(Fc(i),i.tag){case 1:return Dn(i.type)&&Aa(),n=i.flags,n&65536?(i.flags=n&-65537|128,i):null;case 3:return bs(),zt(Ln),zt(gn),qc(),n=i.flags,(n&65536)!==0&&(n&128)===0?(i.flags=n&-65537|128,i):null;case 5:return Yc(i),null;case 13:if(zt(Gt),n=i.memoizedState,n!==null&&n.dehydrated!==null){if(i.alternate===null)throw Error(t(340));Ms()}return n=i.flags,n&65536?(i.flags=n&-65537|128,i):null;case 19:return zt(Gt),null;case 4:return bs(),null;case 10:return Vc(i.type._context),null;case 22:case 23:return Au(),null;case 24:return null;default:return null}}var Ya=!1,_n=!1,bv=typeof WeakSet=="function"?WeakSet:Set,je=null;function Cs(n,i){var o=n.ref;if(o!==null)if(typeof o=="function")try{o(null)}catch(c){Xt(n,i,c)}else o.current=null}function mu(n,i,o){try{o()}catch(c){Xt(n,i,c)}}var bp=!1;function Av(n,i){if(Ac=ha,n=rh(),_c(n)){if("selectionStart"in n)var o={start:n.selectionStart,end:n.selectionEnd};else e:{o=(o=n.ownerDocument)&&o.defaultView||window;var c=o.getSelection&&o.getSelection();if(c&&c.rangeCount!==0){o=c.anchorNode;var f=c.anchorOffset,m=c.focusNode;c=c.focusOffset;try{o.nodeType,m.nodeType}catch{o=null;break e}var T=0,U=-1,G=-1,le=0,_e=0,Se=n,ve=null;t:for(;;){for(var ze;Se!==o||f!==0&&Se.nodeType!==3||(U=T+f),Se!==m||c!==0&&Se.nodeType!==3||(G=T+c),Se.nodeType===3&&(T+=Se.nodeValue.length),(ze=Se.firstChild)!==null;)ve=Se,Se=ze;for(;;){if(Se===n)break t;if(ve===o&&++le===f&&(U=T),ve===m&&++_e===c&&(G=T),(ze=Se.nextSibling)!==null)break;Se=ve,ve=Se.parentNode}Se=ze}o=U===-1||G===-1?null:{start:U,end:G}}else o=null}o=o||{start:0,end:0}}else o=null;for(Cc={focusedElem:n,selectionRange:o},ha=!1,je=i;je!==null;)if(i=je,n=i.child,(i.subtreeFlags&1028)!==0&&n!==null)n.return=i,je=n;else for(;je!==null;){i=je;try{var We=i.alternate;if((i.flags&1024)!==0)switch(i.tag){case 0:case 11:case 15:break;case 1:if(We!==null){var Ye=We.memoizedProps,Kt=We.memoizedState,te=i.stateNode,q=te.getSnapshotBeforeUpdate(i.elementType===i.type?Ye:ai(i.type,Ye),Kt);te.__reactInternalSnapshotBeforeUpdate=q}break;case 3:var ie=i.stateNode.containerInfo;ie.nodeType===1?ie.textContent="":ie.nodeType===9&&ie.documentElement&&ie.removeChild(ie.documentElement);break;case 5:case 6:case 4:case 17:break;default:throw Error(t(163))}}catch(Te){Xt(i,i.return,Te)}if(n=i.sibling,n!==null){n.return=i.return,je=n;break}je=i.return}return We=bp,bp=!1,We}function Oo(n,i,o){var c=i.updateQueue;if(c=c!==null?c.lastEffect:null,c!==null){var f=c=c.next;do{if((f.tag&n)===n){var m=f.destroy;f.destroy=void 0,m!==void 0&&mu(i,o,m)}f=f.next}while(f!==c)}}function $a(n,i){if(i=i.updateQueue,i=i!==null?i.lastEffect:null,i!==null){var o=i=i.next;do{if((o.tag&n)===n){var c=o.create;o.destroy=c()}o=o.next}while(o!==i)}}function gu(n){var i=n.ref;if(i!==null){var o=n.stateNode;switch(n.tag){case 5:n=o;break;default:n=o}typeof i=="function"?i(n):i.current=n}}function Ap(n){var i=n.alternate;i!==null&&(n.alternate=null,Ap(i)),n.child=null,n.deletions=null,n.sibling=null,n.tag===5&&(i=n.stateNode,i!==null&&(delete i[xi],delete i[Ao],delete i[Lc],delete i[cv],delete i[uv])),n.stateNode=null,n.return=null,n.dependencies=null,n.memoizedProps=null,n.memoizedState=null,n.pendingProps=null,n.stateNode=null,n.updateQueue=null}function Cp(n){return n.tag===5||n.tag===3||n.tag===4}function Rp(n){e:for(;;){for(;n.sibling===null;){if(n.return===null||Cp(n.return))return null;n=n.return}for(n.sibling.return=n.return,n=n.sibling;n.tag!==5&&n.tag!==6&&n.tag!==18;){if(n.flags&2||n.child===null||n.tag===4)continue e;n.child.return=n,n=n.child}if(!(n.flags&2))return n.stateNode}}function vu(n,i,o){var c=n.tag;if(c===5||c===6)n=n.stateNode,i?o.nodeType===8?o.parentNode.insertBefore(n,i):o.insertBefore(n,i):(o.nodeType===8?(i=o.parentNode,i.insertBefore(n,o)):(i=o,i.appendChild(n)),o=o._reactRootContainer,o!=null||i.onclick!==null||(i.onclick=Ta));else if(c!==4&&(n=n.child,n!==null))for(vu(n,i,o),n=n.sibling;n!==null;)vu(n,i,o),n=n.sibling}function xu(n,i,o){var c=n.tag;if(c===5||c===6)n=n.stateNode,i?o.insertBefore(n,i):o.appendChild(n);else if(c!==4&&(n=n.child,n!==null))for(xu(n,i,o),n=n.sibling;n!==null;)xu(n,i,o),n=n.sibling}var fn=null,li=!1;function dr(n,i,o){for(o=o.child;o!==null;)Pp(n,i,o),o=o.sibling}function Pp(n,i,o){if(dt&&typeof dt.onCommitFiberUnmount=="function")try{dt.onCommitFiberUnmount(Qe,o)}catch{}switch(o.tag){case 5:_n||Cs(o,i);case 6:var c=fn,f=li;fn=null,dr(n,i,o),fn=c,li=f,fn!==null&&(li?(n=fn,o=o.stateNode,n.nodeType===8?n.parentNode.removeChild(o):n.removeChild(o)):fn.removeChild(o.stateNode));break;case 18:fn!==null&&(li?(n=fn,o=o.stateNode,n.nodeType===8?Nc(n.parentNode,o):n.nodeType===1&&Nc(n,o),go(n)):Nc(fn,o.stateNode));break;case 4:c=fn,f=li,fn=o.stateNode.containerInfo,li=!0,dr(n,i,o),fn=c,li=f;break;case 0:case 11:case 14:case 15:if(!_n&&(c=o.updateQueue,c!==null&&(c=c.lastEffect,c!==null))){f=c=c.next;do{var m=f,T=m.destroy;m=m.tag,T!==void 0&&((m&2)!==0||(m&4)!==0)&&mu(o,i,T),f=f.next}while(f!==c)}dr(n,i,o);break;case 1:if(!_n&&(Cs(o,i),c=o.stateNode,typeof c.componentWillUnmount=="function"))try{c.props=o.memoizedProps,c.state=o.memoizedState,c.componentWillUnmount()}catch(U){Xt(o,i,U)}dr(n,i,o);break;case 21:dr(n,i,o);break;case 22:o.mode&1?(_n=(c=_n)||o.memoizedState!==null,dr(n,i,o),_n=c):dr(n,i,o);break;default:dr(n,i,o)}}function Np(n){var i=n.updateQueue;if(i!==null){n.updateQueue=null;var o=n.stateNode;o===null&&(o=n.stateNode=new bv),i.forEach(function(c){var f=Fv.bind(null,n,c);o.has(c)||(o.add(c),c.then(f,f))})}}function ci(n,i){var o=i.deletions;if(o!==null)for(var c=0;c<o.length;c++){var f=o[c];try{var m=n,T=i,U=T;e:for(;U!==null;){switch(U.tag){case 5:fn=U.stateNode,li=!1;break e;case 3:fn=U.stateNode.containerInfo,li=!0;break e;case 4:fn=U.stateNode.containerInfo,li=!0;break e}U=U.return}if(fn===null)throw Error(t(160));Pp(m,T,f),fn=null,li=!1;var G=f.alternate;G!==null&&(G.return=null),f.return=null}catch(le){Xt(f,i,le)}}if(i.subtreeFlags&12854)for(i=i.child;i!==null;)Lp(i,n),i=i.sibling}function Lp(n,i){var o=n.alternate,c=n.flags;switch(n.tag){case 0:case 11:case 14:case 15:if(ci(i,n),Si(n),c&4){try{Oo(3,n,n.return),$a(3,n)}catch(Ye){Xt(n,n.return,Ye)}try{Oo(5,n,n.return)}catch(Ye){Xt(n,n.return,Ye)}}break;case 1:ci(i,n),Si(n),c&512&&o!==null&&Cs(o,o.return);break;case 5:if(ci(i,n),Si(n),c&512&&o!==null&&Cs(o,o.return),n.flags&32){var f=n.stateNode;try{lt(f,"")}catch(Ye){Xt(n,n.return,Ye)}}if(c&4&&(f=n.stateNode,f!=null)){var m=n.memoizedProps,T=o!==null?o.memoizedProps:m,U=n.type,G=n.updateQueue;if(n.updateQueue=null,G!==null)try{U==="input"&&m.type==="radio"&&m.name!=null&&pt(f,m),Be(U,T);var le=Be(U,m);for(T=0;T<G.length;T+=2){var _e=G[T],Se=G[T+1];_e==="style"?Je(f,Se):_e==="dangerouslySetInnerHTML"?Fe(f,Se):_e==="children"?lt(f,Se):D(f,_e,Se,le)}switch(U){case"input":ft(f,m);break;case"textarea":pe(f,m);break;case"select":var ve=f._wrapperState.wasMultiple;f._wrapperState.wasMultiple=!!m.multiple;var ze=m.value;ze!=null?L(f,!!m.multiple,ze,!1):ve!==!!m.multiple&&(m.defaultValue!=null?L(f,!!m.multiple,m.defaultValue,!0):L(f,!!m.multiple,m.multiple?[]:"",!1))}f[Ao]=m}catch(Ye){Xt(n,n.return,Ye)}}break;case 6:if(ci(i,n),Si(n),c&4){if(n.stateNode===null)throw Error(t(162));f=n.stateNode,m=n.memoizedProps;try{f.nodeValue=m}catch(Ye){Xt(n,n.return,Ye)}}break;case 3:if(ci(i,n),Si(n),c&4&&o!==null&&o.memoizedState.isDehydrated)try{go(i.containerInfo)}catch(Ye){Xt(n,n.return,Ye)}break;case 4:ci(i,n),Si(n);break;case 13:ci(i,n),Si(n),f=n.child,f.flags&8192&&(m=f.memoizedState!==null,f.stateNode.isHidden=m,!m||f.alternate!==null&&f.alternate.memoizedState!==null||(Su=$())),c&4&&Np(n);break;case 22:if(_e=o!==null&&o.memoizedState!==null,n.mode&1?(_n=(le=_n)||_e,ci(i,n),_n=le):ci(i,n),Si(n),c&8192){if(le=n.memoizedState!==null,(n.stateNode.isHidden=le)&&!_e&&(n.mode&1)!==0)for(je=n,_e=n.child;_e!==null;){for(Se=je=_e;je!==null;){switch(ve=je,ze=ve.child,ve.tag){case 0:case 11:case 14:case 15:Oo(4,ve,ve.return);break;case 1:Cs(ve,ve.return);var We=ve.stateNode;if(typeof We.componentWillUnmount=="function"){c=ve,o=ve.return;try{i=c,We.props=i.memoizedProps,We.state=i.memoizedState,We.componentWillUnmount()}catch(Ye){Xt(c,o,Ye)}}break;case 5:Cs(ve,ve.return);break;case 22:if(ve.memoizedState!==null){Up(Se);continue}}ze!==null?(ze.return=ve,je=ze):Up(Se)}_e=_e.sibling}e:for(_e=null,Se=n;;){if(Se.tag===5){if(_e===null){_e=Se;try{f=Se.stateNode,le?(m=f.style,typeof m.setProperty=="function"?m.setProperty("display","none","important"):m.display="none"):(U=Se.stateNode,G=Se.memoizedProps.style,T=G!=null&&G.hasOwnProperty("display")?G.display:null,U.style.display=Xe("display",T))}catch(Ye){Xt(n,n.return,Ye)}}}else if(Se.tag===6){if(_e===null)try{Se.stateNode.nodeValue=le?"":Se.memoizedProps}catch(Ye){Xt(n,n.return,Ye)}}else if((Se.tag!==22&&Se.tag!==23||Se.memoizedState===null||Se===n)&&Se.child!==null){Se.child.return=Se,Se=Se.child;continue}if(Se===n)break e;for(;Se.sibling===null;){if(Se.return===null||Se.return===n)break e;_e===Se&&(_e=null),Se=Se.return}_e===Se&&(_e=null),Se.sibling.return=Se.return,Se=Se.sibling}}break;case 19:ci(i,n),Si(n),c&4&&Np(n);break;case 21:break;default:ci(i,n),Si(n)}}function Si(n){var i=n.flags;if(i&2){try{e:{for(var o=n.return;o!==null;){if(Cp(o)){var c=o;break e}o=o.return}throw Error(t(160))}switch(c.tag){case 5:var f=c.stateNode;c.flags&32&&(lt(f,""),c.flags&=-33);var m=Rp(n);xu(n,m,f);break;case 3:case 4:var T=c.stateNode.containerInfo,U=Rp(n);vu(n,U,T);break;default:throw Error(t(161))}}catch(G){Xt(n,n.return,G)}n.flags&=-3}i&4096&&(n.flags&=-4097)}function Cv(n,i,o){je=n,Dp(n)}function Dp(n,i,o){for(var c=(n.mode&1)!==0;je!==null;){var f=je,m=f.child;if(f.tag===22&&c){var T=f.memoizedState!==null||Ya;if(!T){var U=f.alternate,G=U!==null&&U.memoizedState!==null||_n;U=Ya;var le=_n;if(Ya=T,(_n=G)&&!le)for(je=f;je!==null;)T=je,G=T.child,T.tag===22&&T.memoizedState!==null?Fp(f):G!==null?(G.return=T,je=G):Fp(f);for(;m!==null;)je=m,Dp(m),m=m.sibling;je=f,Ya=U,_n=le}Ip(n)}else(f.subtreeFlags&8772)!==0&&m!==null?(m.return=f,je=m):Ip(n)}}function Ip(n){for(;je!==null;){var i=je;if((i.flags&8772)!==0){var o=i.alternate;try{if((i.flags&8772)!==0)switch(i.tag){case 0:case 11:case 15:_n||$a(5,i);break;case 1:var c=i.stateNode;if(i.flags&4&&!_n)if(o===null)c.componentDidMount();else{var f=i.elementType===i.type?o.memoizedProps:ai(i.type,o.memoizedProps);c.componentDidUpdate(f,o.memoizedState,c.__reactInternalSnapshotBeforeUpdate)}var m=i.updateQueue;m!==null&&Uh(i,m,c);break;case 3:var T=i.updateQueue;if(T!==null){if(o=null,i.child!==null)switch(i.child.tag){case 5:o=i.child.stateNode;break;case 1:o=i.child.stateNode}Uh(i,T,o)}break;case 5:var U=i.stateNode;if(o===null&&i.flags&4){o=U;var G=i.memoizedProps;switch(i.type){case"button":case"input":case"select":case"textarea":G.autoFocus&&o.focus();break;case"img":G.src&&(o.src=G.src)}}break;case 6:break;case 4:break;case 12:break;case 13:if(i.memoizedState===null){var le=i.alternate;if(le!==null){var _e=le.memoizedState;if(_e!==null){var Se=_e.dehydrated;Se!==null&&go(Se)}}}break;case 19:case 17:case 21:case 22:case 23:case 25:break;default:throw Error(t(163))}_n||i.flags&512&&gu(i)}catch(ve){Xt(i,i.return,ve)}}if(i===n){je=null;break}if(o=i.sibling,o!==null){o.return=i.return,je=o;break}je=i.return}}function Up(n){for(;je!==null;){var i=je;if(i===n){je=null;break}var o=i.sibling;if(o!==null){o.return=i.return,je=o;break}je=i.return}}function Fp(n){for(;je!==null;){var i=je;try{switch(i.tag){case 0:case 11:case 15:var o=i.return;try{$a(4,i)}catch(G){Xt(i,o,G)}break;case 1:var c=i.stateNode;if(typeof c.componentDidMount=="function"){var f=i.return;try{c.componentDidMount()}catch(G){Xt(i,f,G)}}var m=i.return;try{gu(i)}catch(G){Xt(i,m,G)}break;case 5:var T=i.return;try{gu(i)}catch(G){Xt(i,T,G)}}}catch(G){Xt(i,i.return,G)}if(i===n){je=null;break}var U=i.sibling;if(U!==null){U.return=i.return,je=U;break}je=i.return}}var Rv=Math.ceil,qa=R.ReactCurrentDispatcher,_u=R.ReactCurrentOwner,Zn=R.ReactCurrentBatchConfig,wt=0,an=null,Zt=null,hn=0,Gn=0,Rs=or(0),tn=0,zo=null,Gr=0,Ka=0,yu=0,Bo=null,Un=null,Su=0,Ps=1/0,Fi=null,Za=!1,Mu=null,fr=null,Ja=!1,hr=null,Qa=0,Ho=0,Eu=null,el=-1,tl=0;function Cn(){return(wt&6)!==0?$():el!==-1?el:el=$()}function pr(n){return(n.mode&1)===0?1:(wt&2)!==0&&hn!==0?hn&-hn:fv.transition!==null?(tl===0&&(tl=bn()),tl):(n=_t,n!==0||(n=window.event,n=n===void 0?16:Of(n.type)),n)}function ui(n,i,o,c){if(50<Ho)throw Ho=0,Eu=null,Error(t(185));qt(n,o,c),((wt&2)===0||n!==an)&&(n===an&&((wt&2)===0&&(Ka|=o),tn===4&&mr(n,hn)),Fn(n,c),o===1&&wt===0&&(i.mode&1)===0&&(Ps=$()+500,Ra&&lr()))}function Fn(n,i){var o=n.callbackNode;Ir(n,i);var c=ri(n,n===an?hn:0);if(c===0)o!==null&&Q(o),n.callbackNode=null,n.callbackPriority=0;else if(i=c&-c,n.callbackPriority!==i){if(o!=null&&Q(o),i===1)n.tag===0?dv(Op.bind(null,n)):Eh(Op.bind(null,n)),av(function(){(wt&6)===0&&lr()}),o=null;else{switch(Pf(c)){case 1:o=Le;break;case 4:o=He;break;case 16:o=Ge;break;case 536870912:o=ot;break;default:o=Ge}o=Xp(o,kp.bind(null,n))}n.callbackPriority=i,n.callbackNode=o}}function kp(n,i){if(el=-1,tl=0,(wt&6)!==0)throw Error(t(327));var o=n.callbackNode;if(Ns()&&n.callbackNode!==o)return null;var c=ri(n,n===an?hn:0);if(c===0)return null;if((c&30)!==0||(c&n.expiredLanes)!==0||i)i=nl(n,c);else{i=c;var f=wt;wt|=2;var m=Bp();(an!==n||hn!==i)&&(Fi=null,Ps=$()+500,Wr(n,i));do try{Lv();break}catch(U){zp(n,U)}while(!0);Hc(),qa.current=m,wt=f,Zt!==null?i=0:(an=null,hn=0,i=tn)}if(i!==0){if(i===2&&(f=Dt(n),f!==0&&(c=f,i=wu(n,f))),i===1)throw o=zo,Wr(n,0),mr(n,c),Fn(n,$()),o;if(i===6)mr(n,c);else{if(f=n.current.alternate,(c&30)===0&&!Pv(f)&&(i=nl(n,c),i===2&&(m=Dt(n),m!==0&&(c=m,i=wu(n,m))),i===1))throw o=zo,Wr(n,0),mr(n,c),Fn(n,$()),o;switch(n.finishedWork=f,n.finishedLanes=c,i){case 0:case 1:throw Error(t(345));case 2:Xr(n,Un,Fi);break;case 3:if(mr(n,c),(c&130023424)===c&&(i=Su+500-$(),10<i)){if(ri(n,0)!==0)break;if(f=n.suspendedLanes,(f&c)!==c){Cn(),n.pingedLanes|=n.suspendedLanes&f;break}n.timeoutHandle=Pc(Xr.bind(null,n,Un,Fi),i);break}Xr(n,Un,Fi);break;case 4:if(mr(n,c),(c&4194240)===c)break;for(i=n.eventTimes,f=-1;0<c;){var T=31-Ct(c);m=1<<T,T=i[T],T>f&&(f=T),c&=~m}if(c=f,c=$()-c,c=(120>c?120:480>c?480:1080>c?1080:1920>c?1920:3e3>c?3e3:4320>c?4320:1960*Rv(c/1960))-c,10<c){n.timeoutHandle=Pc(Xr.bind(null,n,Un,Fi),c);break}Xr(n,Un,Fi);break;case 5:Xr(n,Un,Fi);break;default:throw Error(t(329))}}}return Fn(n,$()),n.callbackNode===o?kp.bind(null,n):null}function wu(n,i){var o=Bo;return n.current.memoizedState.isDehydrated&&(Wr(n,i).flags|=256),n=nl(n,i),n!==2&&(i=Un,Un=o,i!==null&&Tu(i)),n}function Tu(n){Un===null?Un=n:Un.push.apply(Un,n)}function Pv(n){for(var i=n;;){if(i.flags&16384){var o=i.updateQueue;if(o!==null&&(o=o.stores,o!==null))for(var c=0;c<o.length;c++){var f=o[c],m=f.getSnapshot;f=f.value;try{if(!si(m(),f))return!1}catch{return!1}}}if(o=i.child,i.subtreeFlags&16384&&o!==null)o.return=i,i=o;else{if(i===n)break;for(;i.sibling===null;){if(i.return===null||i.return===n)return!0;i=i.return}i.sibling.return=i.return,i=i.sibling}}return!0}function mr(n,i){for(i&=~yu,i&=~Ka,n.suspendedLanes|=i,n.pingedLanes&=~i,n=n.expirationTimes;0<i;){var o=31-Ct(i),c=1<<o;n[o]=-1,i&=~c}}function Op(n){if((wt&6)!==0)throw Error(t(327));Ns();var i=ri(n,0);if((i&1)===0)return Fn(n,$()),null;var o=nl(n,i);if(n.tag!==0&&o===2){var c=Dt(n);c!==0&&(i=c,o=wu(n,c))}if(o===1)throw o=zo,Wr(n,0),mr(n,i),Fn(n,$()),o;if(o===6)throw Error(t(345));return n.finishedWork=n.current.alternate,n.finishedLanes=i,Xr(n,Un,Fi),Fn(n,$()),null}function bu(n,i){var o=wt;wt|=1;try{return n(i)}finally{wt=o,wt===0&&(Ps=$()+500,Ra&&lr())}}function jr(n){hr!==null&&hr.tag===0&&(wt&6)===0&&Ns();var i=wt;wt|=1;var o=Zn.transition,c=_t;try{if(Zn.transition=null,_t=1,n)return n()}finally{_t=c,Zn.transition=o,wt=i,(wt&6)===0&&lr()}}function Au(){Gn=Rs.current,zt(Rs)}function Wr(n,i){n.finishedWork=null,n.finishedLanes=0;var o=n.timeoutHandle;if(o!==-1&&(n.timeoutHandle=-1,ov(o)),Zt!==null)for(o=Zt.return;o!==null;){var c=o;switch(Fc(c),c.tag){case 1:c=c.type.childContextTypes,c!=null&&Aa();break;case 3:bs(),zt(Ln),zt(gn),qc();break;case 5:Yc(c);break;case 4:bs();break;case 13:zt(Gt);break;case 19:zt(Gt);break;case 10:Vc(c.type._context);break;case 22:case 23:Au()}o=o.return}if(an=n,Zt=n=gr(n.current,null),hn=Gn=i,tn=0,zo=null,yu=Ka=Gr=0,Un=Bo=null,Br!==null){for(i=0;i<Br.length;i++)if(o=Br[i],c=o.interleaved,c!==null){o.interleaved=null;var f=c.next,m=o.pending;if(m!==null){var T=m.next;m.next=f,c.next=T}o.pending=c}Br=null}return n}function zp(n,i){do{var o=Zt;try{if(Hc(),za.current=Ga,Ba){for(var c=jt.memoizedState;c!==null;){var f=c.queue;f!==null&&(f.pending=null),c=c.next}Ba=!1}if(Vr=0,on=en=jt=null,Do=!1,Io=0,_u.current=null,o===null||o.return===null){tn=1,zo=i,Zt=null;break}e:{var m=n,T=o.return,U=o,G=i;if(i=hn,U.flags|=32768,G!==null&&typeof G=="object"&&typeof G.then=="function"){var le=G,_e=U,Se=_e.tag;if((_e.mode&1)===0&&(Se===0||Se===11||Se===15)){var ve=_e.alternate;ve?(_e.updateQueue=ve.updateQueue,_e.memoizedState=ve.memoizedState,_e.lanes=ve.lanes):(_e.updateQueue=null,_e.memoizedState=null)}var ze=up(T);if(ze!==null){ze.flags&=-257,dp(ze,T,U,m,i),ze.mode&1&&cp(m,le,i),i=ze,G=le;var We=i.updateQueue;if(We===null){var Ye=new Set;Ye.add(G),i.updateQueue=Ye}else We.add(G);break e}else{if((i&1)===0){cp(m,le,i),Cu();break e}G=Error(t(426))}}else if(Ht&&U.mode&1){var Kt=up(T);if(Kt!==null){(Kt.flags&65536)===0&&(Kt.flags|=256),dp(Kt,T,U,m,i),zc(As(G,U));break e}}m=G=As(G,U),tn!==4&&(tn=2),Bo===null?Bo=[m]:Bo.push(m),m=T;do{switch(m.tag){case 3:m.flags|=65536,i&=-i,m.lanes|=i;var te=ap(m,G,i);Ih(m,te);break e;case 1:U=G;var q=m.type,ie=m.stateNode;if((m.flags&128)===0&&(typeof q.getDerivedStateFromError=="function"||ie!==null&&typeof ie.componentDidCatch=="function"&&(fr===null||!fr.has(ie)))){m.flags|=65536,i&=-i,m.lanes|=i;var Te=lp(m,U,i);Ih(m,Te);break e}}m=m.return}while(m!==null)}Vp(o)}catch(qe){i=qe,Zt===o&&o!==null&&(Zt=o=o.return);continue}break}while(!0)}function Bp(){var n=qa.current;return qa.current=Ga,n===null?Ga:n}function Cu(){(tn===0||tn===3||tn===2)&&(tn=4),an===null||(Gr&268435455)===0&&(Ka&268435455)===0||mr(an,hn)}function nl(n,i){var o=wt;wt|=2;var c=Bp();(an!==n||hn!==i)&&(Fi=null,Wr(n,i));do try{Nv();break}catch(f){zp(n,f)}while(!0);if(Hc(),wt=o,qa.current=c,Zt!==null)throw Error(t(261));return an=null,hn=0,tn}function Nv(){for(;Zt!==null;)Hp(Zt)}function Lv(){for(;Zt!==null&&!ue();)Hp(Zt)}function Hp(n){var i=Wp(n.alternate,n,Gn);n.memoizedProps=n.pendingProps,i===null?Vp(n):Zt=i,_u.current=null}function Vp(n){var i=n;do{var o=i.alternate;if(n=i.return,(i.flags&32768)===0){if(o=wv(o,i,Gn),o!==null){Zt=o;return}}else{if(o=Tv(o,i),o!==null){o.flags&=32767,Zt=o;return}if(n!==null)n.flags|=32768,n.subtreeFlags=0,n.deletions=null;else{tn=6,Zt=null;return}}if(i=i.sibling,i!==null){Zt=i;return}Zt=i=n}while(i!==null);tn===0&&(tn=5)}function Xr(n,i,o){var c=_t,f=Zn.transition;try{Zn.transition=null,_t=1,Dv(n,i,o,c)}finally{Zn.transition=f,_t=c}return null}function Dv(n,i,o,c){do Ns();while(hr!==null);if((wt&6)!==0)throw Error(t(327));o=n.finishedWork;var f=n.finishedLanes;if(o===null)return null;if(n.finishedWork=null,n.finishedLanes=0,o===n.current)throw Error(t(177));n.callbackNode=null,n.callbackPriority=0;var m=o.lanes|o.childLanes;if(mn(n,m),n===an&&(Zt=an=null,hn=0),(o.subtreeFlags&2064)===0&&(o.flags&2064)===0||Ja||(Ja=!0,Xp(Ge,function(){return Ns(),null})),m=(o.flags&15990)!==0,(o.subtreeFlags&15990)!==0||m){m=Zn.transition,Zn.transition=null;var T=_t;_t=1;var U=wt;wt|=4,_u.current=null,Av(n,o),Lp(o,n),Qg(Cc),ha=!!Ac,Cc=Ac=null,n.current=o,Cv(o),de(),wt=U,_t=T,Zn.transition=m}else n.current=o;if(Ja&&(Ja=!1,hr=n,Qa=f),m=n.pendingLanes,m===0&&(fr=null),At(o.stateNode),Fn(n,$()),i!==null)for(c=n.onRecoverableError,o=0;o<i.length;o++)f=i[o],c(f.value,{componentStack:f.stack,digest:f.digest});if(Za)throw Za=!1,n=Mu,Mu=null,n;return(Qa&1)!==0&&n.tag!==0&&Ns(),m=n.pendingLanes,(m&1)!==0?n===Eu?Ho++:(Ho=0,Eu=n):Ho=0,lr(),null}function Ns(){if(hr!==null){var n=Pf(Qa),i=Zn.transition,o=_t;try{if(Zn.transition=null,_t=16>n?16:n,hr===null)var c=!1;else{if(n=hr,hr=null,Qa=0,(wt&6)!==0)throw Error(t(331));var f=wt;for(wt|=4,je=n.current;je!==null;){var m=je,T=m.child;if((je.flags&16)!==0){var U=m.deletions;if(U!==null){for(var G=0;G<U.length;G++){var le=U[G];for(je=le;je!==null;){var _e=je;switch(_e.tag){case 0:case 11:case 15:Oo(8,_e,m)}var Se=_e.child;if(Se!==null)Se.return=_e,je=Se;else for(;je!==null;){_e=je;var ve=_e.sibling,ze=_e.return;if(Ap(_e),_e===le){je=null;break}if(ve!==null){ve.return=ze,je=ve;break}je=ze}}}var We=m.alternate;if(We!==null){var Ye=We.child;if(Ye!==null){We.child=null;do{var Kt=Ye.sibling;Ye.sibling=null,Ye=Kt}while(Ye!==null)}}je=m}}if((m.subtreeFlags&2064)!==0&&T!==null)T.return=m,je=T;else e:for(;je!==null;){if(m=je,(m.flags&2048)!==0)switch(m.tag){case 0:case 11:case 15:Oo(9,m,m.return)}var te=m.sibling;if(te!==null){te.return=m.return,je=te;break e}je=m.return}}var q=n.current;for(je=q;je!==null;){T=je;var ie=T.child;if((T.subtreeFlags&2064)!==0&&ie!==null)ie.return=T,je=ie;else e:for(T=q;je!==null;){if(U=je,(U.flags&2048)!==0)try{switch(U.tag){case 0:case 11:case 15:$a(9,U)}}catch(qe){Xt(U,U.return,qe)}if(U===T){je=null;break e}var Te=U.sibling;if(Te!==null){Te.return=U.return,je=Te;break e}je=U.return}}if(wt=f,lr(),dt&&typeof dt.onPostCommitFiberRoot=="function")try{dt.onPostCommitFiberRoot(Qe,n)}catch{}c=!0}return c}finally{_t=o,Zn.transition=i}}return!1}function Gp(n,i,o){i=As(o,i),i=ap(n,i,1),n=ur(n,i,1),i=Cn(),n!==null&&(qt(n,1,i),Fn(n,i))}function Xt(n,i,o){if(n.tag===3)Gp(n,n,o);else for(;i!==null;){if(i.tag===3){Gp(i,n,o);break}else if(i.tag===1){var c=i.stateNode;if(typeof i.type.getDerivedStateFromError=="function"||typeof c.componentDidCatch=="function"&&(fr===null||!fr.has(c))){n=As(o,n),n=lp(i,n,1),i=ur(i,n,1),n=Cn(),i!==null&&(qt(i,1,n),Fn(i,n));break}}i=i.return}}function Iv(n,i,o){var c=n.pingCache;c!==null&&c.delete(i),i=Cn(),n.pingedLanes|=n.suspendedLanes&o,an===n&&(hn&o)===o&&(tn===4||tn===3&&(hn&130023424)===hn&&500>$()-Su?Wr(n,0):yu|=o),Fn(n,i)}function jp(n,i){i===0&&((n.mode&1)===0?i=1:(i=St,St<<=1,(St&130023424)===0&&(St=4194304)));var o=Cn();n=Di(n,i),n!==null&&(qt(n,i,o),Fn(n,o))}function Uv(n){var i=n.memoizedState,o=0;i!==null&&(o=i.retryLane),jp(n,o)}function Fv(n,i){var o=0;switch(n.tag){case 13:var c=n.stateNode,f=n.memoizedState;f!==null&&(o=f.retryLane);break;case 19:c=n.stateNode;break;default:throw Error(t(314))}c!==null&&c.delete(i),jp(n,o)}var Wp;Wp=function(n,i,o){if(n!==null)if(n.memoizedProps!==i.pendingProps||Ln.current)In=!0;else{if((n.lanes&o)===0&&(i.flags&128)===0)return In=!1,Ev(n,i,o);In=(n.flags&131072)!==0}else In=!1,Ht&&(i.flags&1048576)!==0&&wh(i,Na,i.index);switch(i.lanes=0,i.tag){case 2:var c=i.type;Xa(n,i),n=i.pendingProps;var f=_s(i,gn.current);Ts(i,o),f=Jc(null,i,c,n,f,o);var m=Qc();return i.flags|=1,typeof f=="object"&&f!==null&&typeof f.render=="function"&&f.$$typeof===void 0?(i.tag=1,i.memoizedState=null,i.updateQueue=null,Dn(c)?(m=!0,Ca(i)):m=!1,i.memoizedState=f.state!==null&&f.state!==void 0?f.state:null,Wc(i),f.updater=ja,i.stateNode=f,f._reactInternals=i,su(i,c,n,o),i=cu(null,i,c,!0,m,o)):(i.tag=0,Ht&&m&&Uc(i),An(null,i,f,o),i=i.child),i;case 16:c=i.elementType;e:{switch(Xa(n,i),n=i.pendingProps,f=c._init,c=f(c._payload),i.type=c,f=i.tag=Ov(c),n=ai(c,n),f){case 0:i=lu(null,i,c,n,o);break e;case 1:i=vp(null,i,c,n,o);break e;case 11:i=fp(null,i,c,n,o);break e;case 14:i=hp(null,i,c,ai(c.type,n),o);break e}throw Error(t(306,c,""))}return i;case 0:return c=i.type,f=i.pendingProps,f=i.elementType===c?f:ai(c,f),lu(n,i,c,f,o);case 1:return c=i.type,f=i.pendingProps,f=i.elementType===c?f:ai(c,f),vp(n,i,c,f,o);case 3:e:{if(xp(i),n===null)throw Error(t(387));c=i.pendingProps,m=i.memoizedState,f=m.element,Dh(n,i),ka(i,c,null,o);var T=i.memoizedState;if(c=T.element,m.isDehydrated)if(m={element:c,isDehydrated:!1,cache:T.cache,pendingSuspenseBoundaries:T.pendingSuspenseBoundaries,transitions:T.transitions},i.updateQueue.baseState=m,i.memoizedState=m,i.flags&256){f=As(Error(t(423)),i),i=_p(n,i,c,o,f);break e}else if(c!==f){f=As(Error(t(424)),i),i=_p(n,i,c,o,f);break e}else for(Vn=sr(i.stateNode.containerInfo.firstChild),Hn=i,Ht=!0,oi=null,o=Nh(i,null,c,o),i.child=o;o;)o.flags=o.flags&-3|4096,o=o.sibling;else{if(Ms(),c===f){i=Ui(n,i,o);break e}An(n,i,c,o)}i=i.child}return i;case 5:return Fh(i),n===null&&Oc(i),c=i.type,f=i.pendingProps,m=n!==null?n.memoizedProps:null,T=f.children,Rc(c,f)?T=null:m!==null&&Rc(c,m)&&(i.flags|=32),gp(n,i),An(n,i,T,o),i.child;case 6:return n===null&&Oc(i),null;case 13:return yp(n,i,o);case 4:return Xc(i,i.stateNode.containerInfo),c=i.pendingProps,n===null?i.child=Es(i,null,c,o):An(n,i,c,o),i.child;case 11:return c=i.type,f=i.pendingProps,f=i.elementType===c?f:ai(c,f),fp(n,i,c,f,o);case 7:return An(n,i,i.pendingProps,o),i.child;case 8:return An(n,i,i.pendingProps.children,o),i.child;case 12:return An(n,i,i.pendingProps.children,o),i.child;case 10:e:{if(c=i.type._context,f=i.pendingProps,m=i.memoizedProps,T=f.value,Ut(Ia,c._currentValue),c._currentValue=T,m!==null)if(si(m.value,T)){if(m.children===f.children&&!Ln.current){i=Ui(n,i,o);break e}}else for(m=i.child,m!==null&&(m.return=i);m!==null;){var U=m.dependencies;if(U!==null){T=m.child;for(var G=U.firstContext;G!==null;){if(G.context===c){if(m.tag===1){G=Ii(-1,o&-o),G.tag=2;var le=m.updateQueue;if(le!==null){le=le.shared;var _e=le.pending;_e===null?G.next=G:(G.next=_e.next,_e.next=G),le.pending=G}}m.lanes|=o,G=m.alternate,G!==null&&(G.lanes|=o),Gc(m.return,o,i),U.lanes|=o;break}G=G.next}}else if(m.tag===10)T=m.type===i.type?null:m.child;else if(m.tag===18){if(T=m.return,T===null)throw Error(t(341));T.lanes|=o,U=T.alternate,U!==null&&(U.lanes|=o),Gc(T,o,i),T=m.sibling}else T=m.child;if(T!==null)T.return=m;else for(T=m;T!==null;){if(T===i){T=null;break}if(m=T.sibling,m!==null){m.return=T.return,T=m;break}T=T.return}m=T}An(n,i,f.children,o),i=i.child}return i;case 9:return f=i.type,c=i.pendingProps.children,Ts(i,o),f=qn(f),c=c(f),i.flags|=1,An(n,i,c,o),i.child;case 14:return c=i.type,f=ai(c,i.pendingProps),f=ai(c.type,f),hp(n,i,c,f,o);case 15:return pp(n,i,i.type,i.pendingProps,o);case 17:return c=i.type,f=i.pendingProps,f=i.elementType===c?f:ai(c,f),Xa(n,i),i.tag=1,Dn(c)?(n=!0,Ca(i)):n=!1,Ts(i,o),sp(i,c,f),su(i,c,f,o),cu(null,i,c,!0,n,o);case 19:return Mp(n,i,o);case 22:return mp(n,i,o)}throw Error(t(156,i.tag))};function Xp(n,i){return C(n,i)}function kv(n,i,o,c){this.tag=n,this.key=o,this.sibling=this.child=this.return=this.stateNode=this.type=this.elementType=null,this.index=0,this.ref=null,this.pendingProps=i,this.dependencies=this.memoizedState=this.updateQueue=this.memoizedProps=null,this.mode=c,this.subtreeFlags=this.flags=0,this.deletions=null,this.childLanes=this.lanes=0,this.alternate=null}function Jn(n,i,o,c){return new kv(n,i,o,c)}function Ru(n){return n=n.prototype,!(!n||!n.isReactComponent)}function Ov(n){if(typeof n=="function")return Ru(n)?1:0;if(n!=null){if(n=n.$$typeof,n===B)return 11;if(n===ce)return 14}return 2}function gr(n,i){var o=n.alternate;return o===null?(o=Jn(n.tag,i,n.key,n.mode),o.elementType=n.elementType,o.type=n.type,o.stateNode=n.stateNode,o.alternate=n,n.alternate=o):(o.pendingProps=i,o.type=n.type,o.flags=0,o.subtreeFlags=0,o.deletions=null),o.flags=n.flags&14680064,o.childLanes=n.childLanes,o.lanes=n.lanes,o.child=n.child,o.memoizedProps=n.memoizedProps,o.memoizedState=n.memoizedState,o.updateQueue=n.updateQueue,i=n.dependencies,o.dependencies=i===null?null:{lanes:i.lanes,firstContext:i.firstContext},o.sibling=n.sibling,o.index=n.index,o.ref=n.ref,o}function il(n,i,o,c,f,m){var T=2;if(c=n,typeof n=="function")Ru(n)&&(T=1);else if(typeof n=="string")T=5;else e:switch(n){case k:return Yr(o.children,f,m,i);case j:T=8,f|=8;break;case N:return n=Jn(12,o,i,f|2),n.elementType=N,n.lanes=m,n;case Y:return n=Jn(13,o,i,f),n.elementType=Y,n.lanes=m,n;case ee:return n=Jn(19,o,i,f),n.elementType=ee,n.lanes=m,n;case J:return rl(o,f,m,i);default:if(typeof n=="object"&&n!==null)switch(n.$$typeof){case A:T=10;break e;case V:T=9;break e;case B:T=11;break e;case ce:T=14;break e;case W:T=16,c=null;break e}throw Error(t(130,n==null?n:typeof n,""))}return i=Jn(T,o,i,f),i.elementType=n,i.type=c,i.lanes=m,i}function Yr(n,i,o,c){return n=Jn(7,n,c,i),n.lanes=o,n}function rl(n,i,o,c){return n=Jn(22,n,c,i),n.elementType=J,n.lanes=o,n.stateNode={isHidden:!1},n}function Pu(n,i,o){return n=Jn(6,n,null,i),n.lanes=o,n}function Nu(n,i,o){return i=Jn(4,n.children!==null?n.children:[],n.key,i),i.lanes=o,i.stateNode={containerInfo:n.containerInfo,pendingChildren:null,implementation:n.implementation},i}function zv(n,i,o,c,f){this.tag=i,this.containerInfo=n,this.finishedWork=this.pingCache=this.current=this.pendingChildren=null,this.timeoutHandle=-1,this.callbackNode=this.pendingContext=this.context=null,this.callbackPriority=0,this.eventTimes=pn(0),this.expirationTimes=pn(-1),this.entangledLanes=this.finishedLanes=this.mutableReadLanes=this.expiredLanes=this.pingedLanes=this.suspendedLanes=this.pendingLanes=0,this.entanglements=pn(0),this.identifierPrefix=c,this.onRecoverableError=f,this.mutableSourceEagerHydrationData=null}function Lu(n,i,o,c,f,m,T,U,G){return n=new zv(n,i,o,U,G),i===1?(i=1,m===!0&&(i|=8)):i=0,m=Jn(3,null,null,i),n.current=m,m.stateNode=n,m.memoizedState={element:c,isDehydrated:o,cache:null,transitions:null,pendingSuspenseBoundaries:null},Wc(m),n}function Bv(n,i,o){var c=3<arguments.length&&arguments[3]!==void 0?arguments[3]:null;return{$$typeof:I,key:c==null?null:""+c,children:n,containerInfo:i,implementation:o}}function Yp(n){if(!n)return ar;n=n._reactInternals;e:{if(vi(n)!==n||n.tag!==1)throw Error(t(170));var i=n;do{switch(i.tag){case 3:i=i.stateNode.context;break e;case 1:if(Dn(i.type)){i=i.stateNode.__reactInternalMemoizedMergedChildContext;break e}}i=i.return}while(i!==null);throw Error(t(171))}if(n.tag===1){var o=n.type;if(Dn(o))return Sh(n,o,i)}return i}function $p(n,i,o,c,f,m,T,U,G){return n=Lu(o,c,!0,n,f,m,T,U,G),n.context=Yp(null),o=n.current,c=Cn(),f=pr(o),m=Ii(c,f),m.callback=i??null,ur(o,m,f),n.current.lanes=f,qt(n,f,c),Fn(n,c),n}function sl(n,i,o,c){var f=i.current,m=Cn(),T=pr(f);return o=Yp(o),i.context===null?i.context=o:i.pendingContext=o,i=Ii(m,T),i.payload={element:n},c=c===void 0?null:c,c!==null&&(i.callback=c),n=ur(f,i,T),n!==null&&(ui(n,f,T,m),Fa(n,f,T)),T}function ol(n){if(n=n.current,!n.child)return null;switch(n.child.tag){case 5:return n.child.stateNode;default:return n.child.stateNode}}function qp(n,i){if(n=n.memoizedState,n!==null&&n.dehydrated!==null){var o=n.retryLane;n.retryLane=o!==0&&o<i?o:i}}function Du(n,i){qp(n,i),(n=n.alternate)&&qp(n,i)}function Hv(){return null}var Kp=typeof reportError=="function"?reportError:function(n){console.error(n)};function Iu(n){this._internalRoot=n}al.prototype.render=Iu.prototype.render=function(n){var i=this._internalRoot;if(i===null)throw Error(t(409));sl(n,i,null,null)},al.prototype.unmount=Iu.prototype.unmount=function(){var n=this._internalRoot;if(n!==null){this._internalRoot=null;var i=n.containerInfo;jr(function(){sl(null,n,null,null)}),i[Ri]=null}};function al(n){this._internalRoot=n}al.prototype.unstable_scheduleHydration=function(n){if(n){var i=Df();n={blockedOn:null,target:n,priority:i};for(var o=0;o<nr.length&&i!==0&&i<nr[o].priority;o++);nr.splice(o,0,n),o===0&&Ff(n)}};function Uu(n){return!(!n||n.nodeType!==1&&n.nodeType!==9&&n.nodeType!==11)}function ll(n){return!(!n||n.nodeType!==1&&n.nodeType!==9&&n.nodeType!==11&&(n.nodeType!==8||n.nodeValue!==" react-mount-point-unstable "))}function Zp(){}function Vv(n,i,o,c,f){if(f){if(typeof c=="function"){var m=c;c=function(){var le=ol(T);m.call(le)}}var T=$p(i,c,n,0,null,!1,!1,"",Zp);return n._reactRootContainer=T,n[Ri]=T.current,To(n.nodeType===8?n.parentNode:n),jr(),T}for(;f=n.lastChild;)n.removeChild(f);if(typeof c=="function"){var U=c;c=function(){var le=ol(G);U.call(le)}}var G=Lu(n,0,!1,null,null,!1,!1,"",Zp);return n._reactRootContainer=G,n[Ri]=G.current,To(n.nodeType===8?n.parentNode:n),jr(function(){sl(i,G,o,c)}),G}function cl(n,i,o,c,f){var m=o._reactRootContainer;if(m){var T=m;if(typeof f=="function"){var U=f;f=function(){var G=ol(T);U.call(G)}}sl(i,T,n,f)}else T=Vv(o,i,n,f,c);return ol(T)}Nf=function(n){switch(n.tag){case 3:var i=n.stateNode;if(i.current.memoizedState.isDehydrated){var o=dn(i.pendingLanes);o!==0&&(Ur(i,o|1),Fn(i,$()),(wt&6)===0&&(Ps=$()+500,lr()))}break;case 13:jr(function(){var c=Di(n,1);if(c!==null){var f=Cn();ui(c,n,1,f)}}),Du(n,1)}},oc=function(n){if(n.tag===13){var i=Di(n,134217728);if(i!==null){var o=Cn();ui(i,n,134217728,o)}Du(n,134217728)}},Lf=function(n){if(n.tag===13){var i=pr(n),o=Di(n,i);if(o!==null){var c=Cn();ui(o,n,i,c)}Du(n,i)}},Df=function(){return _t},If=function(n,i){var o=_t;try{return _t=n,i()}finally{_t=o}},Ee=function(n,i,o){switch(i){case"input":if(ft(n,o),i=o.name,o.type==="radio"&&i!=null){for(o=n;o.parentNode;)o=o.parentNode;for(o=o.querySelectorAll("input[name="+JSON.stringify(""+i)+'][type="radio"]'),i=0;i<o.length;i++){var c=o[i];if(c!==n&&c.form===n.form){var f=ba(c);if(!f)throw Error(t(90));gt(c),ft(c,f)}}}break;case"textarea":pe(n,o);break;case"select":i=o.value,i!=null&&L(n,!!o.multiple,i,!1)}},kt=bu,Qt=jr;var Gv={usingClientEntryPoint:!1,Events:[Co,vs,ba,Ie,ut,bu]},Vo={findFiberByHostInstance:Fr,bundleType:0,version:"18.3.1",rendererPackageName:"react-dom"},jv={bundleType:Vo.bundleType,version:Vo.version,rendererPackageName:Vo.rendererPackageName,rendererConfig:Vo.rendererConfig,overrideHookState:null,overrideHookStateDeletePath:null,overrideHookStateRenamePath:null,overrideProps:null,overridePropsDeletePath:null,overridePropsRenamePath:null,setErrorHandler:null,setSuspenseHandler:null,scheduleUpdate:null,currentDispatcherRef:R.ReactCurrentDispatcher,findHostInstanceByFiber:function(n){return n=ca(n),n===null?null:n.stateNode},findFiberByHostInstance:Vo.findFiberByHostInstance||Hv,findHostInstancesForRefresh:null,scheduleRefresh:null,scheduleRoot:null,setRefreshHandler:null,getCurrentFiber:null,reconcilerVersion:"18.3.1-next-f1338f8080-20240426"};if(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__<"u"){var ul=__REACT_DEVTOOLS_GLOBAL_HOOK__;if(!ul.isDisabled&&ul.supportsFiber)try{Qe=ul.inject(jv),dt=ul}catch{}}return kn.__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED=Gv,kn.createPortal=function(n,i){var o=2<arguments.length&&arguments[2]!==void 0?arguments[2]:null;if(!Uu(i))throw Error(t(200));return Bv(n,i,null,o)},kn.createRoot=function(n,i){if(!Uu(n))throw Error(t(299));var o=!1,c="",f=Kp;return i!=null&&(i.unstable_strictMode===!0&&(o=!0),i.identifierPrefix!==void 0&&(c=i.identifierPrefix),i.onRecoverableError!==void 0&&(f=i.onRecoverableError)),i=Lu(n,1,!1,null,null,o,!1,c,f),n[Ri]=i.current,To(n.nodeType===8?n.parentNode:n),new Iu(i)},kn.findDOMNode=function(n){if(n==null)return null;if(n.nodeType===1)return n;var i=n._reactInternals;if(i===void 0)throw typeof n.render=="function"?Error(t(188)):(n=Object.keys(n).join(","),Error(t(268,n)));return n=ca(i),n=n===null?null:n.stateNode,n},kn.flushSync=function(n){return jr(n)},kn.hydrate=function(n,i,o){if(!ll(i))throw Error(t(200));return cl(null,n,i,!0,o)},kn.hydrateRoot=function(n,i,o){if(!Uu(n))throw Error(t(405));var c=o!=null&&o.hydratedSources||null,f=!1,m="",T=Kp;if(o!=null&&(o.unstable_strictMode===!0&&(f=!0),o.identifierPrefix!==void 0&&(m=o.identifierPrefix),o.onRecoverableError!==void 0&&(T=o.onRecoverableError)),i=$p(i,null,n,1,o??null,f,!1,m,T),n[Ri]=i.current,To(n),c)for(n=0;n<c.length;n++)o=c[n],f=o._getVersion,f=f(o._source),i.mutableSourceEagerHydrationData==null?i.mutableSourceEagerHydrationData=[o,f]:i.mutableSourceEagerHydrationData.push(o,f);return new al(i)},kn.render=function(n,i,o){if(!ll(i))throw Error(t(200));return cl(null,n,i,!1,o)},kn.unmountComponentAtNode=function(n){if(!ll(n))throw Error(t(40));return n._reactRootContainer?(jr(function(){cl(null,null,n,!1,function(){n._reactRootContainer=null,n[Ri]=null})}),!0):!1},kn.unstable_batchedUpdates=bu,kn.unstable_renderSubtreeIntoContainer=function(n,i,o,c){if(!ll(o))throw Error(t(200));if(n==null||n._reactInternals===void 0)throw Error(t(38));return cl(n,i,o,!1,c)},kn.version="18.3.1-next-f1338f8080-20240426",kn}var sm;function ex(){if(sm)return Ou.exports;sm=1;function s(){if(!(typeof __REACT_DEVTOOLS_GLOBAL_HOOK__>"u"||typeof __REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE!="function"))try{__REACT_DEVTOOLS_GLOBAL_HOOK__.checkDCE(s)}catch(e){console.error(e)}}return s(),Ou.exports=Qv(),Ou.exports}var om;function tx(){if(om)return dl;om=1;var s=ex();return dl.createRoot=s.createRoot,dl.hydrateRoot=s.hydrateRoot,dl}var nx=tx();const ix=S0(nx);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const rx=s=>s.replace(/([a-z0-9])([A-Z])/g,"$1-$2").toLowerCase(),E0=(...s)=>s.filter((e,t,r)=>!!e&&e.trim()!==""&&r.indexOf(e)===t).join(" ").trim();/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */var sx={xmlns:"http://www.w3.org/2000/svg",width:24,height:24,viewBox:"0 0 24 24",fill:"none",stroke:"currentColor",strokeWidth:2,strokeLinecap:"round",strokeLinejoin:"round"};/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ox=$e.forwardRef(({color:s="currentColor",size:e=24,strokeWidth:t=2,absoluteStrokeWidth:r,className:a="",children:l,iconNode:u,...d},h)=>$e.createElement("svg",{ref:h,...sx,width:e,height:e,stroke:s,strokeWidth:r?Number(t)*24/Number(e):t,className:E0("lucide",a),...d},[...u.map(([p,g])=>$e.createElement(p,g)),...Array.isArray(l)?l:[l]]));/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const rt=(s,e)=>{const t=$e.forwardRef(({className:r,...a},l)=>$e.createElement(ox,{ref:l,iconNode:e,className:E0(`lucide-${rx(s)}`,r),...a}));return t.displayName=`${s}`,t};/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const w0=rt("Activity",[["path",{d:"M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2",key:"169zse"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const T0=rt("Box",[["path",{d:"M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z",key:"hh9hay"}],["path",{d:"m3.3 7 8.7 5 8.7-5",key:"g66t2b"}],["path",{d:"M12 22V12",key:"d0xqtd"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ax=rt("Camera",[["path",{d:"M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z",key:"1tc9qg"}],["circle",{cx:"12",cy:"13",r:"3",key:"1vg3eu"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const lx=rt("Car",[["path",{d:"M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2",key:"5owen"}],["circle",{cx:"7",cy:"17",r:"2",key:"u2ysq9"}],["path",{d:"M9 17h6",key:"r8uit2"}],["circle",{cx:"17",cy:"17",r:"2",key:"axvx0g"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const cx=rt("ChartColumn",[["path",{d:"M3 3v16a2 2 0 0 0 2 2h16",key:"c24i48"}],["path",{d:"M18 17V9",key:"2bz60n"}],["path",{d:"M13 17V5",key:"1frdt8"}],["path",{d:"M8 17v-3",key:"17ska0"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const ux=rt("ChevronDown",[["path",{d:"m6 9 6 6 6-6",key:"qrunsl"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const dx=rt("CircleCheck",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["path",{d:"m9 12 2 2 4-4",key:"dzmm74"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const fx=rt("Compass",[["path",{d:"m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z",key:"9ktpf1"}],["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const hf=rt("Cpu",[["rect",{width:"16",height:"16",x:"4",y:"4",rx:"2",key:"14l7u7"}],["rect",{width:"6",height:"6",x:"9",y:"9",rx:"1",key:"5aljv4"}],["path",{d:"M15 2v2",key:"13l42r"}],["path",{d:"M15 20v2",key:"15mkzm"}],["path",{d:"M2 15h2",key:"1gxd5l"}],["path",{d:"M2 9h2",key:"1bbxkp"}],["path",{d:"M20 15h2",key:"19e6y8"}],["path",{d:"M20 9h2",key:"19tzq7"}],["path",{d:"M9 2v2",key:"165o2o"}],["path",{d:"M9 20v2",key:"i2bqo8"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const hx=rt("Crosshair",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["line",{x1:"22",x2:"18",y1:"12",y2:"12",key:"l9bcsi"}],["line",{x1:"6",x2:"2",y1:"12",y2:"12",key:"13hhkx"}],["line",{x1:"12",x2:"12",y1:"6",y2:"2",key:"10w3f3"}],["line",{x1:"12",x2:"12",y1:"22",y2:"18",key:"15g9kq"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const px=rt("Download",[["path",{d:"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",key:"ih7n3h"}],["polyline",{points:"7 10 12 15 17 10",key:"2ggqvy"}],["line",{x1:"12",x2:"12",y1:"15",y2:"3",key:"1vk2je"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const mx=rt("Eye",[["path",{d:"M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0",key:"1nclc0"}],["circle",{cx:"12",cy:"12",r:"3",key:"1v7zrd"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const gx=rt("Film",[["rect",{width:"18",height:"18",x:"3",y:"3",rx:"2",key:"afitv7"}],["path",{d:"M7 3v18",key:"bbkbws"}],["path",{d:"M3 7.5h4",key:"zfgn84"}],["path",{d:"M3 12h18",key:"1i2n21"}],["path",{d:"M3 16.5h4",key:"1230mu"}],["path",{d:"M17 3v18",key:"in4fa5"}],["path",{d:"M17 7.5h4",key:"myr1c1"}],["path",{d:"M17 16.5h4",key:"go4c1d"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const b0=rt("FolderOpen",[["path",{d:"m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2",key:"usdka0"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const vx=rt("Gauge",[["path",{d:"m12 14 4-4",key:"9kzdfg"}],["path",{d:"M3.34 19a10 10 0 1 1 17.32 0",key:"19p75a"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const xx=rt("GitBranch",[["line",{x1:"6",x2:"6",y1:"3",y2:"15",key:"17qcm7"}],["circle",{cx:"18",cy:"6",r:"3",key:"1h7g24"}],["circle",{cx:"6",cy:"18",r:"3",key:"fqmcym"}],["path",{d:"M18 9a9 9 0 0 1-9 9",key:"n2h4wq"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const _x=rt("HardDrive",[["line",{x1:"22",x2:"2",y1:"12",y2:"12",key:"1y58io"}],["path",{d:"M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z",key:"oot6mr"}],["line",{x1:"6",x2:"6.01",y1:"16",y2:"16",key:"sgf278"}],["line",{x1:"10",x2:"10.01",y1:"16",y2:"16",key:"1l4acy"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const yx=rt("LayoutGrid",[["rect",{width:"7",height:"7",x:"3",y:"3",rx:"1",key:"1g98yp"}],["rect",{width:"7",height:"7",x:"14",y:"3",rx:"1",key:"6d4xhi"}],["rect",{width:"7",height:"7",x:"14",y:"14",rx:"1",key:"nxv5o0"}],["rect",{width:"7",height:"7",x:"3",y:"14",rx:"1",key:"1bb6yr"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Sx=rt("LoaderCircle",[["path",{d:"M21 12a9 9 0 1 1-6.219-8.56",key:"13zald"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Mx=rt("LockOpen",[["rect",{width:"18",height:"11",x:"3",y:"11",rx:"2",ry:"2",key:"1w4ew1"}],["path",{d:"M7 11V7a5 5 0 0 1 9.9-1",key:"1mm8w8"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ex=rt("Lock",[["rect",{width:"18",height:"11",x:"3",y:"11",rx:"2",ry:"2",key:"1w4ew1"}],["path",{d:"M7 11V7a5 5 0 0 1 10 0v4",key:"fwvmzm"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const wx=rt("Microscope",[["path",{d:"M6 18h8",key:"1borvv"}],["path",{d:"M3 22h18",key:"8prr45"}],["path",{d:"M14 22a7 7 0 1 0 0-14h-1",key:"1jwaiy"}],["path",{d:"M9 14h2",key:"197e7h"}],["path",{d:"M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2Z",key:"1bmzmy"}],["path",{d:"M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3",key:"1drr47"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Tx=rt("MoveHorizontal",[["path",{d:"m18 8 4 4-4 4",key:"1ak13k"}],["path",{d:"M2 12h20",key:"9i4pu4"}],["path",{d:"m6 8-4 4 4 4",key:"15zrgr"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const am=rt("OctagonAlert",[["path",{d:"M12 16h.01",key:"1drbdi"}],["path",{d:"M12 8v4",key:"1got3b"}],["path",{d:"M15.312 2a2 2 0 0 1 1.414.586l4.688 4.688A2 2 0 0 1 22 8.688v6.624a2 2 0 0 1-.586 1.414l-4.688 4.688a2 2 0 0 1-1.414.586H8.688a2 2 0 0 1-1.414-.586l-4.688-4.688A2 2 0 0 1 2 15.312V8.688a2 2 0 0 1 .586-1.414l4.688-4.688A2 2 0 0 1 8.688 2z",key:"1fd625"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const bx=rt("Pause",[["rect",{x:"14",y:"4",width:"4",height:"16",rx:"1",key:"zuxfzm"}],["rect",{x:"6",y:"4",width:"4",height:"16",rx:"1",key:"1okwgv"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ax=rt("PersonStanding",[["circle",{cx:"12",cy:"5",r:"1",key:"gxeob9"}],["path",{d:"m9 20 3-6 3 6",key:"se2kox"}],["path",{d:"m6 8 6 2 6-2",key:"4o3us4"}],["path",{d:"M12 10v4",key:"1kjpxc"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Cx=rt("Play",[["polygon",{points:"6 3 20 12 6 21 6 3",key:"1oa8hb"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const A0=rt("Radio",[["path",{d:"M4.9 19.1C1 15.2 1 8.8 4.9 4.9",key:"1vaf9d"}],["path",{d:"M7.8 16.2c-2.3-2.3-2.3-6.1 0-8.5",key:"u1ii0m"}],["circle",{cx:"12",cy:"12",r:"2",key:"1c9p78"}],["path",{d:"M16.2 7.8c2.3 2.3 2.3 6.1 0 8.5",key:"1j5fej"}],["path",{d:"M19.1 4.9C23 8.8 23 15.1 19.1 19",key:"10b0cb"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Rx=rt("Repeat",[["path",{d:"m17 2 4 4-4 4",key:"nntrym"}],["path",{d:"M3 11v-1a4 4 0 0 1 4-4h14",key:"84bu3i"}],["path",{d:"m7 22-4-4 4-4",key:"1wqhfi"}],["path",{d:"M21 13v1a4 4 0 0 1-4 4H3",key:"1rx37r"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const C0=rt("RotateCcw",[["path",{d:"M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8",key:"1357e3"}],["path",{d:"M3 3v5h5",key:"1xhq8a"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Px=rt("ScanLine",[["path",{d:"M3 7V5a2 2 0 0 1 2-2h2",key:"aa7l1z"}],["path",{d:"M17 3h2a2 2 0 0 1 2 2v2",key:"4qcy5o"}],["path",{d:"M21 17v2a2 2 0 0 1-2 2h-2",key:"6vwrx8"}],["path",{d:"M7 21H5a2 2 0 0 1-2-2v-2",key:"ioqczr"}],["path",{d:"M7 12h10",key:"b7w52i"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Nx=rt("ShieldAlert",[["path",{d:"M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",key:"oel41y"}],["path",{d:"M12 8v4",key:"1got3b"}],["path",{d:"M12 16h.01",key:"1drbdi"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const R0=rt("Sigma",[["path",{d:"M18 7V5a1 1 0 0 0-1-1H6.5a.5.5 0 0 0-.4.8l4.5 6a2 2 0 0 1 0 2.4l-4.5 6a.5.5 0 0 0 .4.8H17a1 1 0 0 0 1-1v-2",key:"wuwx1p"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Lx=rt("SkipBack",[["polygon",{points:"19 20 9 12 19 4 19 20",key:"o2sva"}],["line",{x1:"5",x2:"5",y1:"19",y2:"5",key:"1ocqjk"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Dx=rt("SkipForward",[["polygon",{points:"5 4 15 12 5 20 5 4",key:"16p6eg"}],["line",{x1:"19",x2:"19",y1:"5",y2:"19",key:"futhcm"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ix=rt("SlidersVertical",[["line",{x1:"4",x2:"4",y1:"21",y2:"14",key:"1p332r"}],["line",{x1:"4",x2:"4",y1:"10",y2:"3",key:"gb41h5"}],["line",{x1:"12",x2:"12",y1:"21",y2:"12",key:"hf2csr"}],["line",{x1:"12",x2:"12",y1:"8",y2:"3",key:"1kfi7u"}],["line",{x1:"20",x2:"20",y1:"21",y2:"16",key:"1lhrwl"}],["line",{x1:"20",x2:"20",y1:"12",y2:"3",key:"16vvfq"}],["line",{x1:"2",x2:"6",y1:"14",y2:"14",key:"1uebub"}],["line",{x1:"10",x2:"14",y1:"8",y2:"8",key:"1yglbp"}],["line",{x1:"18",x2:"22",y1:"16",y2:"16",key:"1jxqpz"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ux=rt("Sparkles",[["path",{d:"M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z",key:"4pj2yx"}],["path",{d:"M20 3v4",key:"1olli1"}],["path",{d:"M22 5h-4",key:"1gvqau"}],["path",{d:"M4 17v2",key:"vumght"}],["path",{d:"M5 18H3",key:"zchphs"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Fx=rt("SquareSplitHorizontal",[["path",{d:"M8 19H5c-1 0-2-1-2-2V7c0-1 1-2 2-2h3",key:"lubmu8"}],["path",{d:"M16 5h3c1 0 2 1 2 2v10c0 1-1 2-2 2h-3",key:"1ag34g"}],["line",{x1:"12",x2:"12",y1:"4",y2:"20",key:"1tx1rr"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const lm=rt("Target",[["circle",{cx:"12",cy:"12",r:"10",key:"1mglay"}],["circle",{cx:"12",cy:"12",r:"6",key:"1vlfrh"}],["circle",{cx:"12",cy:"12",r:"2",key:"1c9p78"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const kx=rt("TrafficCone",[["path",{d:"M9.3 6.2a4.55 4.55 0 0 0 5.4 0",key:"flyxqv"}],["path",{d:"M7.9 10.7c.9.8 2.4 1.3 4.1 1.3s3.2-.5 4.1-1.3",key:"1nlxxg"}],["path",{d:"M13.9 3.5a1.93 1.93 0 0 0-3.8-.1l-3 10c-.1.2-.1.4-.1.6 0 1.7 2.2 3 5 3s5-1.3 5-3c0-.2 0-.4-.1-.5Z",key:"vz7x1l"}],["path",{d:"m7.5 12.2-4.7 2.7c-.5.3-.8.7-.8 1.1s.3.8.8 1.1l7.6 4.5c.9.5 2.1.5 3 0l7.6-4.5c.7-.3 1-.7 1-1.1s-.3-.8-.8-1.1l-4.7-2.8",key:"1xfzlw"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Ox=rt("TriangleAlert",[["path",{d:"m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3",key:"wmoenq"}],["path",{d:"M12 9v4",key:"juzpu7"}],["path",{d:"M12 17h.01",key:"p32p05"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Hl=rt("Upload",[["path",{d:"M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",key:"ih7n3h"}],["polyline",{points:"17 8 12 3 7 8",key:"t8dd8p"}],["line",{x1:"12",x2:"12",y1:"3",y2:"15",key:"widbto"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const zx=rt("Video",[["path",{d:"m16 13 5.223 3.482a.5.5 0 0 0 .777-.416V7.87a.5.5 0 0 0-.752-.432L16 10.5",key:"ftymec"}],["rect",{x:"2",y:"6",width:"14",height:"12",rx:"2",key:"158x01"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Bx=rt("Volume2",[["path",{d:"M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z",key:"uqj9uw"}],["path",{d:"M16 9a5 5 0 0 1 0 6",key:"1q6k2b"}],["path",{d:"M19.364 18.364a9 9 0 0 0 0-12.728",key:"ijwkga"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Hx=rt("VolumeX",[["path",{d:"M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z",key:"uqj9uw"}],["line",{x1:"22",x2:"16",y1:"9",y2:"15",key:"1ewh16"}],["line",{x1:"16",x2:"22",y1:"9",y2:"15",key:"5ykzw1"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Vx=rt("Waves",[["path",{d:"M2 6c.6.5 1.2 1 2.5 1C7 7 7 5 9.5 5c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",key:"knzxuh"}],["path",{d:"M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",key:"2jd2cc"}],["path",{d:"M2 18c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",key:"rd2r6e"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const Gx=rt("Webcam",[["circle",{cx:"12",cy:"10",r:"8",key:"1gshiw"}],["circle",{cx:"12",cy:"10",r:"3",key:"ilqhr7"}],["path",{d:"M7 22h10",key:"10w4w3"}],["path",{d:"M12 22v-4",key:"1utk9m"}]]);/**
 * @license lucide-react v0.469.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const jx=rt("X",[["path",{d:"M18 6 6 18",key:"1bl5f8"}],["path",{d:"m6 6 12 12",key:"d8bk6v"}]]),Wx={1:"annotated",2:"raw",3:"depth",4:"bev"};class Xx{constructor(){xr(this,"ws",null);xr(this,"listeners",{annotated:new Set,raw:new Set,depth:new Set,bev:new Set});xr(this,"lastBitmap",{});xr(this,"reconnectTimer",null);xr(this,"decoding",{annotated:!1,raw:!1,depth:!1,bev:!1})}ensureConnected(){if(this.ws&&(this.ws.readyState===WebSocket.OPEN||this.ws.readyState===WebSocket.CONNECTING))return;const t=`${window.location.protocol==="https:"?"wss:":"ws:"}//${window.location.host}/ws/video`,r=new WebSocket(t);r.binaryType="arraybuffer",this.ws=r,r.onopen=()=>{this.pushSubscriptions()},r.onmessage=a=>{if(!(a.data instanceof ArrayBuffer)||a.data.byteLength<4)return;const l=new Uint8Array(a.data),u=Wx[l[0]];if(!u)return;const d=this.listeners[u];if(!d||d.size===0||this.decoding[u])return;this.decoding[u]=!0;const h=new Blob([l.subarray(1)],{type:"image/jpeg"});createImageBitmap(h).then(p=>{const g=this.lastBitmap[u];if(this.lastBitmap[u]=p,d.forEach(x=>{try{x(p)}catch{}}),g&&g!==p)try{g.close()}catch{}}).catch(()=>{}).finally(()=>{this.decoding[u]=!1})},r.onclose=()=>{this.ws=null,this.hasAnyListeners()&&(this.reconnectTimer&&window.clearTimeout(this.reconnectTimer),this.reconnectTimer=window.setTimeout(()=>this.ensureConnected(),700))},r.onerror=()=>{r.close()}}hasAnyListeners(){return Object.keys(this.listeners).some(e=>this.listeners[e].size>0)}pushSubscriptions(){if(!this.ws||this.ws.readyState!==WebSocket.OPEN)return;const e=Object.keys(this.listeners).filter(t=>this.listeners[t].size>0);try{this.ws.send(JSON.stringify({streams:e}))}catch{}}subscribe(e,t){this.listeners[e].add(t),this.ensureConnected(),this.pushSubscriptions();const r=this.lastBitmap[e];if(r)try{t(r)}catch{}return()=>{this.listeners[e].delete(t),this.pushSubscriptions()}}}const Yx=new Xx,qs=({stream:s,className:e="w-full h-full",fit:t="fill"})=>{const r=$e.useRef(null);return $e.useEffect(()=>Yx.subscribe(s,l=>{const u=r.current;if(!u)return;(u.width!==l.width||u.height!==l.height)&&(u.width=l.width,u.height=l.height);const d=u.getContext("2d");d&&d.drawImage(l,0,0,u.width,u.height)}),[s]),M.jsx("canvas",{ref:r,className:`${e} ${t==="contain"?"object-contain":"object-fill"} block`})},$x=[{key:"composite",label:"Fusion"},{key:"raw",label:"Raw BEV"},{key:"edges",label:"Canny"},{key:"hough",label:"Hough"},{key:"windows",label:"9-Win"},{key:"poly",label:"Poly"}],cm=({telemetry:s,onUpdateConfig:e})=>{var a;const t=s==null?void 0:s.lanes,r=((a=s==null?void 0:s.config)==null?void 0:a.bev_xray_stage)||"composite";return M.jsxs("div",{className:"relative w-full h-full rounded-xl overflow-hidden glass-panel flex flex-col select-none",children:[M.jsxs("div",{className:"flex items-center justify-between px-3 py-1.5 border-b border-slate-800/80 bg-obsidian-950/75 gap-2",children:[M.jsxs("div",{className:"flex items-center gap-1.5 shrink-0",children:[M.jsx(Px,{className:"w-3.5 h-3.5 text-cyan-400"}),M.jsx("span",{className:"text-[11px] font-semibold tracking-wider uppercase text-cyan-100",children:"BEV Lane X-Ray"}),M.jsx("span",{className:`px-1.5 py-0.5 rounded text-[9px] font-mono border ${t!=null&&t.ok?"bg-emerald-500/20 border-emerald-400/40 text-emerald-300":"bg-amber-500/20 border-amber-400/40 text-amber-300"}`,children:t!=null&&t.ok?"LOCK":"SEARCH"})]}),M.jsx("div",{className:"flex items-center gap-0.5 bg-obsidian-900/90 border border-slate-800 rounded-md p-0.5 overflow-x-auto",children:$x.map(l=>M.jsx("button",{onClick:()=>e({bev_xray_stage:l.key}),className:`px-1.5 py-0.5 rounded text-[9px] font-mono whitespace-nowrap transition-colors ${r===l.key?"bg-cyan-500/30 text-cyan-100 border border-cyan-400/50":"text-slate-400 hover:text-slate-200"}`,children:l.label},l.key))})]}),M.jsxs("div",{className:"relative flex-1 min-h-0 bg-obsidian-950 flex items-center justify-center overflow-hidden",children:[M.jsx(qs,{stream:"bev",className:"h-full w-full",fit:"contain"}),t&&M.jsxs("div",{className:"absolute bottom-2 left-2 right-2 px-2.5 py-1.5 rounded-lg bg-obsidian-950/85 border border-slate-700/60 backdrop-blur-md",children:[M.jsxs("div",{className:"flex items-center justify-between text-[9px] font-mono mb-1",children:[M.jsxs("span",{className:"text-cyan-300 flex items-center gap-1",children:[M.jsx(xx,{className:"w-3 h-3"}),"HOUGH=",t.hough_lines," · PX(L/R)=",t.left_px,"/",t.right_px]}),M.jsxs("span",{className:"text-emerald-300",children:["OFFSET ",t.lateral_offset_m>=0?"+":"",t.lateral_offset_m.toFixed(2),"m · R=",t.curvature_radius_m>2500?"∞":`${Math.round(t.curvature_radius_m)}m`]})]}),M.jsx("div",{className:"h-5 flex items-end gap-[2px]",children:(t.histogram||[]).map((l,u)=>M.jsx("div",{className:`flex-1 rounded-t-sm ${u<16?"bg-cyan-400/80":"bg-indigo-400/80"}`,style:{height:`${Math.max(8,Math.round(l*100))}%`}},u))})]})]})]})},qx=["turbo","inferno","plasma","viridis","magma"],um=({telemetry:s,onUpdateConfig:e,onResetInvert:t})=>{var u;const r=s==null?void 0:s.depth,a=r==null?void 0:r.histogram,l=((u=s==null?void 0:s.config)==null?void 0:u.depth_colormap)||"turbo";return M.jsxs("div",{className:"relative w-full h-full rounded-xl overflow-hidden glass-panel flex flex-col select-none",children:[M.jsxs("div",{className:"flex items-center justify-between px-3 py-1.5 border-b border-slate-800/80 bg-obsidian-950/75",children:[M.jsxs("div",{className:"flex items-center gap-1.5",children:[M.jsx(Vx,{className:"w-3.5 h-3.5 text-violet-400"}),M.jsx("span",{className:"text-[11px] font-semibold tracking-wider uppercase text-violet-100",children:"Depth Anything V2"}),r&&M.jsx("span",{className:`ml-1 px-1.5 py-0.5 rounded text-[9px] font-mono border ${r.invert?"bg-violet-500/20 border-violet-400/40 text-violet-200":"bg-sky-500/20 border-sky-400/40 text-sky-200"}`,children:r.invert?"INV: BIG=CLOSE":"STD: SMALL=CLOSE"})]}),M.jsx("div",{className:"flex items-center gap-1",children:qx.map(d=>M.jsx("button",{onClick:()=>e({depth_colormap:d}),className:`px-1.5 py-0.5 rounded text-[9px] uppercase font-mono transition-colors ${l===d?"bg-violet-500/30 text-violet-100 border border-violet-400/50":"text-slate-400 hover:text-slate-200"}`,children:d.slice(0,3)},d))})]}),M.jsxs("div",{className:"relative flex-1 min-h-0 bg-obsidian-950 overflow-hidden",children:[M.jsx(qs,{stream:"depth",className:"w-full h-full",fit:"fill"}),a&&M.jsxs("div",{className:"absolute bottom-2 left-2 right-2 px-2.5 py-1.5 rounded-lg bg-obsidian-950/85 border border-slate-700/60 backdrop-blur-md",children:[M.jsxs("div",{className:"flex items-center justify-between text-[9px] font-mono mb-1",children:[M.jsxs("span",{className:"text-slate-300 flex items-center gap-1",children:[M.jsx(w0,{className:"w-3 h-3 text-violet-400"}),"ROAD DEPTH D_road"]}),M.jsxs("div",{className:"flex items-center gap-2.5",children:[M.jsxs("span",{className:"text-cyan-300",children:["p30=",r==null?void 0:r.p30.toFixed(2)]}),M.jsxs("span",{className:"text-amber-300",children:["p60=",r==null?void 0:r.p60.toFixed(2)]}),M.jsxs("span",{className:"text-emerald-300",children:["ρ=",r==null?void 0:r.rho.toFixed(2)," (n=",r==null?void 0:r.rho_samples,")"]}),M.jsxs("button",{onClick:t,title:"Unlock and re-calibrate auto-invert correlation",className:"flex items-center gap-0.5 px-1.5 py-0.5 rounded bg-slate-800/80 hover:bg-violet-500/30 text-slate-200 border border-slate-700",children:[r!=null&&r.invert_locked?M.jsx(Ex,{className:"w-2.5 h-2.5 text-amber-300"}):M.jsx(Mx,{className:"w-2.5 h-2.5 text-emerald-300"}),M.jsx("span",{children:r!=null&&r.invert_locked?"LOCKED":"WARMUP"})]})]})]}),M.jsxs("div",{className:"relative h-7 flex items-end gap-[2px]",children:[a.bins.map((d,h)=>M.jsx("div",{className:"flex-1 rounded-t-sm bg-gradient-to-t from-violet-600/80 to-cyan-400/90",style:{height:`${Math.max(8,Math.round(d*100))}%`}},h)),M.jsx("div",{style:{left:`${a.p30_pos*100}%`},className:"absolute top-0 bottom-0 w-0.5 bg-cyan-300 shadow-[0_0_8px_#22d3ee]",title:"p30 Road Depth Percentile"}),M.jsx("div",{style:{left:`${a.p60_pos*100}%`},className:"absolute top-0 bottom-0 w-0.5 bg-amber-300 shadow-[0_0_8px_#fbbf24]",title:"p60 Road Depth Percentile"})]})]})]})]})},Kx=({open:s,telemetry:e,selectedEntityId:t,onClose:r})=>{var d,h,p,g,x;if($e.useEffect(()=>{if(!s)return;const _=S=>{S.key==="Escape"&&r()};return window.addEventListener("keydown",_),()=>window.removeEventListener("keydown",_)},[s,r]),!s)return null;const a=((d=e==null?void 0:e.entities)==null?void 0:d.find(_=>_.id===t))||((h=e==null?void 0:e.entities)==null?void 0:h[0]),l=e==null?void 0:e.depth,u=e==null?void 0:e.lanes;return M.jsx("div",{onClick:r,className:"fixed inset-0 z-50 bg-obsidian-950/80 backdrop-blur-md flex items-center justify-center p-4",children:M.jsxs("div",{onClick:_=>_.stopPropagation(),className:"w-full max-w-5xl h-[84vh] rounded-2xl glass-panel border border-cyan-500/35 flex flex-col overflow-hidden shadow-2xl",children:[M.jsxs("div",{className:"px-5 py-3.5 border-b border-slate-800 flex items-center justify-between bg-obsidian-950/75",children:[M.jsxs("div",{className:"flex items-center gap-2.5",children:[M.jsx("div",{className:"w-8 h-8 rounded-lg bg-indigo-500/20 border border-indigo-400/50 flex items-center justify-center",children:M.jsx(R0,{className:"w-4 h-4 text-indigo-300"})}),M.jsxs("div",{children:[M.jsx("h2",{className:"text-sm font-bold text-slate-100",children:"Live Mathematical & Algorithmic X-Ray (Explanation.pdf)"}),M.jsxs("p",{className:"text-[11px] font-mono text-slate-400",children:["Real-time telemetry values substituted live into the pipeline equations · Frame #",(e==null?void 0:e.frame_idx)??0]})]})]}),M.jsx("button",{type:"button","aria-label":"Close Math X-Ray",onClick:r,className:"p-1.5 rounded-lg bg-obsidian-850 hover:bg-slate-800 border border-slate-700 text-slate-300 hover:text-white cursor-pointer",children:M.jsx(jx,{className:"w-4 h-4"})})]}),M.jsxs("div",{className:"flex-1 overflow-y-auto p-5 grid grid-cols-1 md:grid-cols-2 gap-4 font-mono text-xs",children:[M.jsxs("div",{className:"rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2",children:[M.jsx("div",{className:"text-cyan-300 font-semibold text-xs",children:"§3 · Intersection over Union (IoU) & Greedy Matching"}),M.jsxs("div",{className:"p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed",children:["IoU(A, B) = A_∩ / (A_A + A_B − A_∩)",M.jsx("br",{}),"Accept match (i, j) ⇔ S_ij ≥ τ_match (",(g=(p=e==null?void 0:e.config)==null?void 0:p.track_iou_thr)==null?void 0:g.toFixed(2),")"]}),M.jsxs("div",{className:"grid grid-cols-3 gap-2 text-[11px]",children:[M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"ACTIVE TRACKS"}),M.jsx("div",{className:"text-cyan-200 font-bold",children:((x=e==null?void 0:e.entities)==null?void 0:x.length)??0})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"LAST MATCH IoU"}),M.jsx("div",{className:"text-emerald-300 font-bold",children:a?a.last_iou.toFixed(3):"—"})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"DEDUP τ_dedup"}),M.jsx("div",{className:"text-slate-200 font-bold",children:"0.70"})]})]})]}),M.jsxs("div",{className:"rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2",children:[M.jsxs("div",{className:"text-emerald-300 font-semibold text-xs",children:["§4 · Recursive Kalman Filter ",a?`(${a.id} · ${a.label})`:""]}),M.jsxs("div",{className:"p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed",children:["x_k⁻ = F x_(k−1)⁺ , P_k⁻ = F P_(k−1)⁺ Fᵀ + Q",M.jsx("br",{}),"x_k⁺ = x_k⁻ + K_k (z_k − H x_k⁻)"]}),a?M.jsxs("div",{className:"grid grid-cols-2 gap-2 text-[11px]",children:[M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"x_k⁺ = [cx, cy, vx, vy]ᵀ"}),M.jsxs("div",{className:"text-emerald-200",children:["[",a.kalman_state.map(_=>_.toFixed(1)).join(", "),"]"]})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"INNOVATION y_k & GAIN K_k"}),M.jsxs("div",{className:"text-amber-200",children:["y=[",a.innovation.join(", "),"] · K=",a.kalman_gain[0].toFixed(3)]})]})]}):M.jsx("div",{className:"text-slate-500 text-[11px]",children:"No tracked entity in frame yet."})]}),M.jsxs("div",{className:"rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2",children:[M.jsx("div",{className:"text-violet-300 font-semibold text-xs",children:"§5 · Road-Region Depth Percentiles & Auto-Invert ρ"}),M.jsxs("div",{className:"p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed",children:["d_obj = median","{","D(u,v) | v ∈ [y₂ − ⌊0.35h⌋, y₂]","}",M.jsx("br",{}),"ρ = (1/N) Σ ỹ_i d̃_i  (ρ > 0 ⇒ bigger = closer)"]}),M.jsxs("div",{className:"grid grid-cols-3 gap-2 text-[11px]",children:[M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"p30 / p60 (D_road)"}),M.jsxs("div",{className:"text-cyan-200",children:[l==null?void 0:l.p30.toFixed(2)," / ",l==null?void 0:l.p60.toFixed(2)]})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsxs("div",{className:"text-[9px] text-slate-500",children:["PEARSON ρ (N=",l==null?void 0:l.rho_samples,")"]}),M.jsx("div",{className:"text-violet-200 font-bold",children:l==null?void 0:l.rho.toFixed(3)})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"INVERT LOCK"}),M.jsxs("div",{className:"text-emerald-300",children:[l!=null&&l.invert?"TRUE":"FALSE"," (",l!=null&&l.invert_locked?"LOCK":"EMA",")"]})]})]})]}),M.jsxs("div",{className:"rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2",children:[M.jsx("div",{className:"text-sky-300 font-semibold text-xs",children:"§6 · Bird's-Eye-View Planar Homography H_(img→bev)"}),M.jsx("div",{className:"p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200",children:"p' ∼ H p ,  x' = u'/w' ,  y' = v'/w'"}),(u==null?void 0:u.H_img2bev)&&M.jsx("div",{className:"p-2 rounded bg-obsidian-950/80 border border-slate-800 text-[10px] text-sky-200 space-y-1",children:u.H_img2bev.map((_,S)=>M.jsx("div",{className:"grid grid-cols-3 gap-2 tabular-nums",children:_.map((E,w)=>M.jsx("span",{children:E.toFixed(4)},w))},S))})]}),M.jsxs("div",{className:"rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2",children:[M.jsx("div",{className:"text-amber-300 font-semibold text-xs",children:"§7 · Probabilistic Hough Transform Proposals"}),M.jsxs("div",{className:"p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed",children:["ρ(θ) = x_i cos(θ) + y_i sin(θ)",M.jsx("br",{}),"Keep near-vertical BEV segments (|Δy| ≥ 20 px) → Morph Close/Dilate"]}),M.jsxs("div",{className:"grid grid-cols-3 gap-2 text-[11px]",children:[M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"HOUGH SEGMENTS"}),M.jsx("div",{className:"text-amber-200 font-bold",children:(u==null?void 0:u.hough_lines)??0})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"LEFT PIXELS"}),M.jsx("div",{className:"text-cyan-200 font-bold",children:(u==null?void 0:u.left_px)??0})]}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/70 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"RIGHT PIXELS"}),M.jsx("div",{className:"text-indigo-200 font-bold",children:(u==null?void 0:u.right_px)??0})]})]})]}),M.jsxs("div",{className:"rounded-xl bg-obsidian-900/85 border border-slate-800 p-4 space-y-2",children:[M.jsx("div",{className:"text-pink-300 font-semibold text-xs",children:"§8 · Sliding Windows & Least-Squares Quadratic Fit"}),M.jsx("div",{className:"p-2.5 rounded-lg bg-obsidian-950 border border-slate-800/80 text-[11px] text-slate-200 leading-relaxed",children:"β̂ = (AᵀA)⁻¹ Aᵀ x ,  x_center(y) = ½(x_left(y) + x_right(y))"}),M.jsxs("div",{className:"p-2 rounded bg-obsidian-950/80 border border-slate-800 text-[10px] space-y-1 text-slate-200",children:[M.jsxs("div",{className:"text-cyan-300",children:["x_L(y) ="," ",u!=null&&u.left_fit?`${u.left_fit[0].toExponential(2)}y² + ${u.left_fit[1].toFixed(3)}y + ${u.left_fit[2].toFixed(1)}`:"Searching…"]}),M.jsxs("div",{className:"text-indigo-300",children:["x_R(y) ="," ",u!=null&&u.right_fit?`${u.right_fit[0].toExponential(2)}y² + ${u.right_fit[1].toFixed(3)}y + ${u.right_fit[2].toFixed(1)}`:"Searching…"]}),M.jsxs("div",{className:"text-emerald-300 pt-0.5",children:["Ego Offset = ",u?`${u.lateral_offset_m>=0?"+":""}${u.lateral_offset_m.toFixed(3)} m`:"—"," · Curvature R = ",u?u.curvature_radius_m>2500?"∞ (Straight)":`${u.curvature_radius_m.toFixed(0)} m`:"—"]})]})]})]})]})})},Zx=({telemetry:s,onPlayback:e,onUpdateConfig:t})=>{var E;const r=!!(s!=null&&s.playing),a=(s==null?void 0:s.frame_idx)??0,l=(s==null?void 0:s.total_frames)??0,u=(s==null?void 0:s.source_fps)||24,d=(s==null?void 0:s.source_mode)==="webcam",h=((E=s==null?void 0:s.config)==null?void 0:E.loop_video)??!0,p=(s==null?void 0:s.events)||[],g=l>0?Math.min(100,a/l*100):0,x=a/Math.max(1,u),_=l/Math.max(1,u),S=w=>{const y=Math.floor(w/60),v=w%60;return`${String(y).padStart(2,"0")}:${v.toFixed(1).padStart(4,"0")}`};return M.jsxs("footer",{className:"h-12 shrink-0 px-3 bg-obsidian-950/95 border-t border-slate-800/85 flex items-center gap-3 select-none",children:[M.jsxs("div",{className:"flex items-center gap-1",children:[M.jsx("button",{disabled:d,onClick:()=>e("step",{delta:-5}),title:"Step back 5 frames",className:"h-8 w-8 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 disabled:opacity-40 border border-slate-700/70 flex items-center justify-center text-slate-300",children:M.jsx(Lx,{className:"w-3.5 h-3.5"})}),M.jsx("button",{onClick:()=>e("toggle"),title:"Play / Pause (Space)",className:"h-8 w-10 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/50 flex items-center justify-center text-cyan-200 shadow-glowCyan",children:r?M.jsx(bx,{className:"w-4 h-4"}):M.jsx(Cx,{className:"w-4 h-4 ml-0.5"})}),M.jsx("button",{disabled:d,onClick:()=>e("step",{delta:1}),title:"Step forward 1 frame (Right Arrow)",className:"h-8 w-8 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 disabled:opacity-40 border border-slate-700/70 flex items-center justify-center text-slate-300",children:M.jsx(Dx,{className:"w-3.5 h-3.5"})}),M.jsx("button",{disabled:d,onClick:()=>t({loop_video:!h}),title:"Loop scenario playback",className:`h-8 w-8 rounded-lg border flex items-center justify-center transition-colors ${h?"bg-cyan-500/15 border-cyan-400/40 text-cyan-300":"bg-obsidian-850 border-slate-700/70 text-slate-500"}`,children:M.jsx(Rx,{className:"w-3.5 h-3.5"})})]}),M.jsx("div",{className:"flex-1 flex flex-col justify-center",children:M.jsxs("div",{className:"relative h-5 flex items-center",children:[M.jsx("div",{className:"w-full h-1.5 rounded-full bg-slate-800 overflow-hidden",children:M.jsx("div",{className:"h-full bg-gradient-to-r from-cyan-400 to-indigo-400 transition-[width] duration-75",style:{width:`${d?100:g}%`}})}),!d&&l>0&&M.jsx("div",{className:"absolute inset-0 pointer-events-none",children:p.map((w,y)=>{const v=Math.min(99,Math.max(1,w.frame/l*100)),P=w.level==="CRITICAL_AEB";return M.jsx("button",{onClick:()=>e("seek",{frame:Math.max(0,w.frame-2)}),title:`Frame ${w.frame} (${w.level}): ${w.summary}`,style:{left:`${v}%`},className:`pointer-events-auto absolute top-1/2 -translate-x-1/2 -translate-y-1/2 w-2.5 h-3.5 rounded-sm border transition-transform hover:scale-125 z-20 ${P?"bg-rose-500 border-rose-200 shadow-glowRed":"bg-amber-400 border-amber-100"}`},`${w.frame}-${y}`)})}),!d&&l>0&&M.jsx("input",{type:"range",min:0,max:Math.max(1,l-1),value:Math.min(Math.max(0,l-1),a),onChange:w=>e("seek",{frame:Number(w.target.value)}),className:"absolute inset-0 w-full opacity-0 cursor-pointer z-10"})]})}),M.jsxs("div",{className:"flex items-center gap-3 font-mono text-[11px] shrink-0",children:[p.length>0&&M.jsxs("div",{className:"flex items-center gap-1 px-2 py-0.5 rounded bg-rose-500/15 border border-rose-500/40 text-rose-200 text-[10px]",children:[M.jsx(Ox,{className:"w-3 h-3 text-rose-400"}),M.jsxs("span",{children:[p.length," Events"]})]}),M.jsx("div",{className:"text-slate-300 tabular-nums",children:d?M.jsxs("span",{className:"text-emerald-400",children:["● LIVE STREAM · F",a]}):M.jsxs(M.Fragment,{children:[M.jsx("span",{className:"text-cyan-300",children:S(x)}),M.jsxs("span",{className:"text-slate-500",children:[" / ",S(_)]}),M.jsxs("span",{className:"text-slate-500 ml-2",children:["[",a,"/",l,"]"]})]})})]})]})};/**
 * @license
 * Copyright 2010-2024 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const pf="171",Jx=0,dm=1,Qx=2,P0=1,e_=2,Gi=3,Rr=0,On=1,Mn=2,Ar=0,Ks=1,fm=2,hm=3,pm=4,t_=5,ns=100,n_=101,i_=102,r_=103,s_=104,o_=200,a_=201,l_=202,c_=203,wd=204,Td=205,u_=206,d_=207,f_=208,h_=209,p_=210,m_=211,g_=212,v_=213,x_=214,bd=0,Ad=1,Cd=2,eo=3,Rd=4,Pd=5,Nd=6,Ld=7,N0=0,__=1,y_=2,Cr=0,S_=1,M_=2,E_=3,w_=4,T_=5,b_=6,A_=7,L0=300,to=301,no=302,Dd=303,Id=304,nc=306,Ud=1e3,rs=1001,Fd=1002,gi=1003,C_=1004,fl=1005,Ei=1006,Hu=1007,ss=1008,Ki=1009,D0=1010,I0=1011,ea=1012,mf=1013,os=1014,Wi=1015,na=1016,gf=1017,vf=1018,io=1020,U0=35902,F0=1021,k0=1022,pi=1023,O0=1024,z0=1025,Zs=1026,ro=1027,B0=1028,xf=1029,H0=1030,_f=1031,yf=1033,Vl=33776,Gl=33777,jl=33778,Wl=33779,kd=35840,Od=35841,zd=35842,Bd=35843,Hd=36196,Vd=37492,Gd=37496,jd=37808,Wd=37809,Xd=37810,Yd=37811,$d=37812,qd=37813,Kd=37814,Zd=37815,Jd=37816,Qd=37817,ef=37818,tf=37819,nf=37820,rf=37821,Xl=36492,sf=36494,of=36495,V0=36283,af=36284,lf=36285,cf=36286,R_=3200,P_=3201,G0=0,N_=1,br="",ei="srgb",so="srgb-linear",$l="linear",It="srgb",Ls=7680,mm=519,L_=512,D_=513,I_=514,j0=515,U_=516,F_=517,k_=518,O_=519,gm=35044,vm="300 es",Xi=2e3,ql=2001;class ao{addEventListener(e,t){this._listeners===void 0&&(this._listeners={});const r=this._listeners;r[e]===void 0&&(r[e]=[]),r[e].indexOf(t)===-1&&r[e].push(t)}hasEventListener(e,t){if(this._listeners===void 0)return!1;const r=this._listeners;return r[e]!==void 0&&r[e].indexOf(t)!==-1}removeEventListener(e,t){if(this._listeners===void 0)return;const a=this._listeners[e];if(a!==void 0){const l=a.indexOf(t);l!==-1&&a.splice(l,1)}}dispatchEvent(e){if(this._listeners===void 0)return;const r=this._listeners[e.type];if(r!==void 0){e.target=this;const a=r.slice(0);for(let l=0,u=a.length;l<u;l++)a[l].call(this,e);e.target=null}}}const yn=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];let xm=1234567;const Js=Math.PI/180,ta=180/Math.PI;function lo(){const s=Math.random()*4294967295|0,e=Math.random()*4294967295|0,t=Math.random()*4294967295|0,r=Math.random()*4294967295|0;return(yn[s&255]+yn[s>>8&255]+yn[s>>16&255]+yn[s>>24&255]+"-"+yn[e&255]+yn[e>>8&255]+"-"+yn[e>>16&15|64]+yn[e>>24&255]+"-"+yn[t&63|128]+yn[t>>8&255]+"-"+yn[t>>16&255]+yn[t>>24&255]+yn[r&255]+yn[r>>8&255]+yn[r>>16&255]+yn[r>>24&255]).toLowerCase()}function vt(s,e,t){return Math.max(e,Math.min(t,s))}function Sf(s,e){return(s%e+e)%e}function z_(s,e,t,r,a){return r+(s-e)*(a-r)/(t-e)}function B_(s,e,t){return s!==e?(t-s)/(e-s):0}function Zo(s,e,t){return(1-t)*s+t*e}function H_(s,e,t,r){return Zo(s,e,1-Math.exp(-t*r))}function V_(s,e=1){return e-Math.abs(Sf(s,e*2)-e)}function G_(s,e,t){return s<=e?0:s>=t?1:(s=(s-e)/(t-e),s*s*(3-2*s))}function j_(s,e,t){return s<=e?0:s>=t?1:(s=(s-e)/(t-e),s*s*s*(s*(s*6-15)+10))}function W_(s,e){return s+Math.floor(Math.random()*(e-s+1))}function X_(s,e){return s+Math.random()*(e-s)}function Y_(s){return s*(.5-Math.random())}function $_(s){s!==void 0&&(xm=s);let e=xm+=1831565813;return e=Math.imul(e^e>>>15,e|1),e^=e+Math.imul(e^e>>>7,e|61),((e^e>>>14)>>>0)/4294967296}function q_(s){return s*Js}function K_(s){return s*ta}function Z_(s){return(s&s-1)===0&&s!==0}function J_(s){return Math.pow(2,Math.ceil(Math.log(s)/Math.LN2))}function Q_(s){return Math.pow(2,Math.floor(Math.log(s)/Math.LN2))}function ey(s,e,t,r,a){const l=Math.cos,u=Math.sin,d=l(t/2),h=u(t/2),p=l((e+r)/2),g=u((e+r)/2),x=l((e-r)/2),_=u((e-r)/2),S=l((r-e)/2),E=u((r-e)/2);switch(a){case"XYX":s.set(d*g,h*x,h*_,d*p);break;case"YZY":s.set(h*_,d*g,h*x,d*p);break;case"ZXZ":s.set(h*x,h*_,d*g,d*p);break;case"XZX":s.set(d*g,h*E,h*S,d*p);break;case"YXY":s.set(h*S,d*g,h*E,d*p);break;case"ZYZ":s.set(h*E,h*S,d*g,d*p);break;default:console.warn("THREE.MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+a)}}function Xs(s,e){switch(e.constructor){case Float32Array:return s;case Uint32Array:return s/4294967295;case Uint16Array:return s/65535;case Uint8Array:return s/255;case Int32Array:return Math.max(s/2147483647,-1);case Int16Array:return Math.max(s/32767,-1);case Int8Array:return Math.max(s/127,-1);default:throw new Error("Invalid component type.")}}function Rn(s,e){switch(e.constructor){case Float32Array:return s;case Uint32Array:return Math.round(s*4294967295);case Uint16Array:return Math.round(s*65535);case Uint8Array:return Math.round(s*255);case Int32Array:return Math.round(s*2147483647);case Int16Array:return Math.round(s*32767);case Int8Array:return Math.round(s*127);default:throw new Error("Invalid component type.")}}const Vu={DEG2RAD:Js,RAD2DEG:ta,generateUUID:lo,clamp:vt,euclideanModulo:Sf,mapLinear:z_,inverseLerp:B_,lerp:Zo,damp:H_,pingpong:V_,smoothstep:G_,smootherstep:j_,randInt:W_,randFloat:X_,randFloatSpread:Y_,seededRandom:$_,degToRad:q_,radToDeg:K_,isPowerOfTwo:Z_,ceilPowerOfTwo:J_,floorPowerOfTwo:Q_,setQuaternionFromProperEuler:ey,normalize:Rn,denormalize:Xs};class Ke{constructor(e=0,t=0){Ke.prototype.isVector2=!0,this.x=e,this.y=t}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,t){return this.x=e,this.y=t,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const t=this.x,r=this.y,a=e.elements;return this.x=a[0]*t+a[3]*r+a[6],this.y=a[1]*t+a[4]*r+a[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,t){return this.x=vt(this.x,e.x,t.x),this.y=vt(this.y,e.y,t.y),this}clampScalar(e,t){return this.x=vt(this.x,e,t),this.y=vt(this.y,e,t),this}clampLength(e,t){const r=this.length();return this.divideScalar(r||1).multiplyScalar(vt(r,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const r=this.dot(e)/t;return Math.acos(vt(r,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,r=this.y-e.y;return t*t+r*r}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this}lerpVectors(e,t,r){return this.x=e.x+(t.x-e.x)*r,this.y=e.y+(t.y-e.y)*r,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this}rotateAround(e,t){const r=Math.cos(t),a=Math.sin(t),l=this.x-e.x,u=this.y-e.y;return this.x=l*r-u*a+e.x,this.y=l*a+u*r+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}}class ht{constructor(e,t,r,a,l,u,d,h,p){ht.prototype.isMatrix3=!0,this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,t,r,a,l,u,d,h,p)}set(e,t,r,a,l,u,d,h,p){const g=this.elements;return g[0]=e,g[1]=a,g[2]=d,g[3]=t,g[4]=l,g[5]=h,g[6]=r,g[7]=u,g[8]=p,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const t=this.elements,r=e.elements;return t[0]=r[0],t[1]=r[1],t[2]=r[2],t[3]=r[3],t[4]=r[4],t[5]=r[5],t[6]=r[6],t[7]=r[7],t[8]=r[8],this}extractBasis(e,t,r){return e.setFromMatrix3Column(this,0),t.setFromMatrix3Column(this,1),r.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const t=e.elements;return this.set(t[0],t[4],t[8],t[1],t[5],t[9],t[2],t[6],t[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const r=e.elements,a=t.elements,l=this.elements,u=r[0],d=r[3],h=r[6],p=r[1],g=r[4],x=r[7],_=r[2],S=r[5],E=r[8],w=a[0],y=a[3],v=a[6],P=a[1],D=a[4],R=a[7],F=a[2],I=a[5],k=a[8];return l[0]=u*w+d*P+h*F,l[3]=u*y+d*D+h*I,l[6]=u*v+d*R+h*k,l[1]=p*w+g*P+x*F,l[4]=p*y+g*D+x*I,l[7]=p*v+g*R+x*k,l[2]=_*w+S*P+E*F,l[5]=_*y+S*D+E*I,l[8]=_*v+S*R+E*k,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[3]*=e,t[6]*=e,t[1]*=e,t[4]*=e,t[7]*=e,t[2]*=e,t[5]*=e,t[8]*=e,this}determinant(){const e=this.elements,t=e[0],r=e[1],a=e[2],l=e[3],u=e[4],d=e[5],h=e[6],p=e[7],g=e[8];return t*u*g-t*d*p-r*l*g+r*d*h+a*l*p-a*u*h}invert(){const e=this.elements,t=e[0],r=e[1],a=e[2],l=e[3],u=e[4],d=e[5],h=e[6],p=e[7],g=e[8],x=g*u-d*p,_=d*h-g*l,S=p*l-u*h,E=t*x+r*_+a*S;if(E===0)return this.set(0,0,0,0,0,0,0,0,0);const w=1/E;return e[0]=x*w,e[1]=(a*p-g*r)*w,e[2]=(d*r-a*u)*w,e[3]=_*w,e[4]=(g*t-a*h)*w,e[5]=(a*l-d*t)*w,e[6]=S*w,e[7]=(r*h-p*t)*w,e[8]=(u*t-r*l)*w,this}transpose(){let e;const t=this.elements;return e=t[1],t[1]=t[3],t[3]=e,e=t[2],t[2]=t[6],t[6]=e,e=t[5],t[5]=t[7],t[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const t=this.elements;return e[0]=t[0],e[1]=t[3],e[2]=t[6],e[3]=t[1],e[4]=t[4],e[5]=t[7],e[6]=t[2],e[7]=t[5],e[8]=t[8],this}setUvTransform(e,t,r,a,l,u,d){const h=Math.cos(l),p=Math.sin(l);return this.set(r*h,r*p,-r*(h*u+p*d)+u+e,-a*p,a*h,-a*(-p*u+h*d)+d+t,0,0,1),this}scale(e,t){return this.premultiply(Gu.makeScale(e,t)),this}rotate(e){return this.premultiply(Gu.makeRotation(-e)),this}translate(e,t){return this.premultiply(Gu.makeTranslation(e,t)),this}makeTranslation(e,t){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,t,0,0,1),this}makeRotation(e){const t=Math.cos(e),r=Math.sin(e);return this.set(t,-r,0,r,t,0,0,0,1),this}makeScale(e,t){return this.set(e,0,0,0,t,0,0,0,1),this}equals(e){const t=this.elements,r=e.elements;for(let a=0;a<9;a++)if(t[a]!==r[a])return!1;return!0}fromArray(e,t=0){for(let r=0;r<9;r++)this.elements[r]=e[r+t];return this}toArray(e=[],t=0){const r=this.elements;return e[t]=r[0],e[t+1]=r[1],e[t+2]=r[2],e[t+3]=r[3],e[t+4]=r[4],e[t+5]=r[5],e[t+6]=r[6],e[t+7]=r[7],e[t+8]=r[8],e}clone(){return new this.constructor().fromArray(this.elements)}}const Gu=new ht;function W0(s){for(let e=s.length-1;e>=0;--e)if(s[e]>=65535)return!0;return!1}function Kl(s){return document.createElementNS("http://www.w3.org/1999/xhtml",s)}function ty(){const s=Kl("canvas");return s.style.display="block",s}const _m={};function Ys(s){s in _m||(_m[s]=!0,console.warn(s))}function ny(s,e,t){return new Promise(function(r,a){function l(){switch(s.clientWaitSync(e,s.SYNC_FLUSH_COMMANDS_BIT,0)){case s.WAIT_FAILED:a();break;case s.TIMEOUT_EXPIRED:setTimeout(l,t);break;default:r()}}setTimeout(l,t)})}function iy(s){const e=s.elements;e[2]=.5*e[2]+.5*e[3],e[6]=.5*e[6]+.5*e[7],e[10]=.5*e[10]+.5*e[11],e[14]=.5*e[14]+.5*e[15]}function ry(s){const e=s.elements;e[11]===-1?(e[10]=-e[10]-1,e[14]=-e[14]):(e[10]=-e[10],e[14]=-e[14]+1)}const ym=new ht().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),Sm=new ht().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function sy(){const s={enabled:!0,workingColorSpace:so,spaces:{},convert:function(a,l,u){return this.enabled===!1||l===u||!l||!u||(this.spaces[l].transfer===It&&(a.r=$i(a.r),a.g=$i(a.g),a.b=$i(a.b)),this.spaces[l].primaries!==this.spaces[u].primaries&&(a.applyMatrix3(this.spaces[l].toXYZ),a.applyMatrix3(this.spaces[u].fromXYZ)),this.spaces[u].transfer===It&&(a.r=Qs(a.r),a.g=Qs(a.g),a.b=Qs(a.b))),a},fromWorkingColorSpace:function(a,l){return this.convert(a,this.workingColorSpace,l)},toWorkingColorSpace:function(a,l){return this.convert(a,l,this.workingColorSpace)},getPrimaries:function(a){return this.spaces[a].primaries},getTransfer:function(a){return a===br?$l:this.spaces[a].transfer},getLuminanceCoefficients:function(a,l=this.workingColorSpace){return a.fromArray(this.spaces[l].luminanceCoefficients)},define:function(a){Object.assign(this.spaces,a)},_getMatrix:function(a,l,u){return a.copy(this.spaces[l].toXYZ).multiply(this.spaces[u].fromXYZ)},_getDrawingBufferColorSpace:function(a){return this.spaces[a].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(a=this.workingColorSpace){return this.spaces[a].workingColorSpaceConfig.unpackColorSpace}},e=[.64,.33,.3,.6,.15,.06],t=[.2126,.7152,.0722],r=[.3127,.329];return s.define({[so]:{primaries:e,whitePoint:r,transfer:$l,toXYZ:ym,fromXYZ:Sm,luminanceCoefficients:t,workingColorSpaceConfig:{unpackColorSpace:ei},outputColorSpaceConfig:{drawingBufferColorSpace:ei}},[ei]:{primaries:e,whitePoint:r,transfer:It,toXYZ:ym,fromXYZ:Sm,luminanceCoefficients:t,outputColorSpaceConfig:{drawingBufferColorSpace:ei}}}),s}const Pt=sy();function $i(s){return s<.04045?s*.0773993808:Math.pow(s*.9478672986+.0521327014,2.4)}function Qs(s){return s<.0031308?s*12.92:1.055*Math.pow(s,.41666)-.055}let Ds;class oy{static getDataURL(e){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let t;if(e instanceof HTMLCanvasElement)t=e;else{Ds===void 0&&(Ds=Kl("canvas")),Ds.width=e.width,Ds.height=e.height;const r=Ds.getContext("2d");e instanceof ImageData?r.putImageData(e,0,0):r.drawImage(e,0,0,e.width,e.height),t=Ds}return t.width>2048||t.height>2048?(console.warn("THREE.ImageUtils.getDataURL: Image converted to jpg for performance reasons",e),t.toDataURL("image/jpeg",.6)):t.toDataURL("image/png")}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const t=Kl("canvas");t.width=e.width,t.height=e.height;const r=t.getContext("2d");r.drawImage(e,0,0,e.width,e.height);const a=r.getImageData(0,0,e.width,e.height),l=a.data;for(let u=0;u<l.length;u++)l[u]=$i(l[u]/255)*255;return r.putImageData(a,0,0),t}else if(e.data){const t=e.data.slice(0);for(let r=0;r<t.length;r++)t instanceof Uint8Array||t instanceof Uint8ClampedArray?t[r]=Math.floor($i(t[r]/255)*255):t[r]=$i(t[r]);return{data:t,width:e.width,height:e.height}}else return console.warn("THREE.ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let ay=0;class X0{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:ay++}),this.uuid=lo(),this.data=e,this.dataReady=!0,this.version=0}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const r={uuid:this.uuid,url:""},a=this.data;if(a!==null){let l;if(Array.isArray(a)){l=[];for(let u=0,d=a.length;u<d;u++)a[u].isDataTexture?l.push(ju(a[u].image)):l.push(ju(a[u]))}else l=ju(a);r.url=l}return t||(e.images[this.uuid]=r),r}}function ju(s){return typeof HTMLImageElement<"u"&&s instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&s instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&s instanceof ImageBitmap?oy.getDataURL(s):s.data?{data:Array.from(s.data),width:s.width,height:s.height,type:s.data.constructor.name}:(console.warn("THREE.Texture: Unable to serialize Texture."),{})}let ly=0;class zn extends ao{constructor(e=zn.DEFAULT_IMAGE,t=zn.DEFAULT_MAPPING,r=rs,a=rs,l=Ei,u=ss,d=pi,h=Ki,p=zn.DEFAULT_ANISOTROPY,g=br){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:ly++}),this.uuid=lo(),this.name="",this.source=new X0(e),this.mipmaps=[],this.mapping=t,this.channel=0,this.wrapS=r,this.wrapT=a,this.magFilter=l,this.minFilter=u,this.anisotropy=p,this.format=d,this.internalFormat=null,this.type=h,this.offset=new Ke(0,0),this.repeat=new Ke(1,1),this.center=new Ke(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new ht,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=g,this.userData={},this.version=0,this.onUpdate=null,this.isRenderTargetTexture=!1,this.pmremVersion=0}get image(){return this.source.data}set image(e=null){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}toJSON(e){const t=e===void 0||typeof e=="string";if(!t&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const r={metadata:{version:4.6,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(r.userData=this.userData),t||(e.textures[this.uuid]=r),r}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==L0)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case Ud:e.x=e.x-Math.floor(e.x);break;case rs:e.x=e.x<0?0:1;break;case Fd:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case Ud:e.y=e.y-Math.floor(e.y);break;case rs:e.y=e.y<0?0:1;break;case Fd:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}zn.DEFAULT_IMAGE=null;zn.DEFAULT_MAPPING=L0;zn.DEFAULT_ANISOTROPY=1;class $t{constructor(e=0,t=0,r=0,a=1){$t.prototype.isVector4=!0,this.x=e,this.y=t,this.z=r,this.w=a}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,t,r,a){return this.x=e,this.y=t,this.z=r,this.w=a,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;case 3:this.w=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this.w=e.w+t.w,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this.w+=e.w*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this.w=e.w-t.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const t=this.x,r=this.y,a=this.z,l=this.w,u=e.elements;return this.x=u[0]*t+u[4]*r+u[8]*a+u[12]*l,this.y=u[1]*t+u[5]*r+u[9]*a+u[13]*l,this.z=u[2]*t+u[6]*r+u[10]*a+u[14]*l,this.w=u[3]*t+u[7]*r+u[11]*a+u[15]*l,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const t=Math.sqrt(1-e.w*e.w);return t<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/t,this.y=e.y/t,this.z=e.z/t),this}setAxisAngleFromRotationMatrix(e){let t,r,a,l;const h=e.elements,p=h[0],g=h[4],x=h[8],_=h[1],S=h[5],E=h[9],w=h[2],y=h[6],v=h[10];if(Math.abs(g-_)<.01&&Math.abs(x-w)<.01&&Math.abs(E-y)<.01){if(Math.abs(g+_)<.1&&Math.abs(x+w)<.1&&Math.abs(E+y)<.1&&Math.abs(p+S+v-3)<.1)return this.set(1,0,0,0),this;t=Math.PI;const D=(p+1)/2,R=(S+1)/2,F=(v+1)/2,I=(g+_)/4,k=(x+w)/4,j=(E+y)/4;return D>R&&D>F?D<.01?(r=0,a=.707106781,l=.707106781):(r=Math.sqrt(D),a=I/r,l=k/r):R>F?R<.01?(r=.707106781,a=0,l=.707106781):(a=Math.sqrt(R),r=I/a,l=j/a):F<.01?(r=.707106781,a=.707106781,l=0):(l=Math.sqrt(F),r=k/l,a=j/l),this.set(r,a,l,t),this}let P=Math.sqrt((y-E)*(y-E)+(x-w)*(x-w)+(_-g)*(_-g));return Math.abs(P)<.001&&(P=1),this.x=(y-E)/P,this.y=(x-w)/P,this.z=(_-g)/P,this.w=Math.acos((p+S+v-1)/2),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this.w=t[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,t){return this.x=vt(this.x,e.x,t.x),this.y=vt(this.y,e.y,t.y),this.z=vt(this.z,e.z,t.z),this.w=vt(this.w,e.w,t.w),this}clampScalar(e,t){return this.x=vt(this.x,e,t),this.y=vt(this.y,e,t),this.z=vt(this.z,e,t),this.w=vt(this.w,e,t),this}clampLength(e,t){const r=this.length();return this.divideScalar(r||1).multiplyScalar(vt(r,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this.w+=(e.w-this.w)*t,this}lerpVectors(e,t,r){return this.x=e.x+(t.x-e.x)*r,this.y=e.y+(t.y-e.y)*r,this.z=e.z+(t.z-e.z)*r,this.w=e.w+(t.w-e.w)*r,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this.w=e[t+3],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e[t+3]=this.w,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this.w=e.getW(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}}class cy extends ao{constructor(e=1,t=1,r={}){super(),this.isRenderTarget=!0,this.width=e,this.height=t,this.depth=1,this.scissor=new $t(0,0,e,t),this.scissorTest=!1,this.viewport=new $t(0,0,e,t);const a={width:e,height:t,depth:1};r=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:Ei,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1},r);const l=new zn(a,r.mapping,r.wrapS,r.wrapT,r.magFilter,r.minFilter,r.format,r.type,r.anisotropy,r.colorSpace);l.flipY=!1,l.generateMipmaps=r.generateMipmaps,l.internalFormat=r.internalFormat,this.textures=[];const u=r.count;for(let d=0;d<u;d++)this.textures[d]=l.clone(),this.textures[d].isRenderTargetTexture=!0;this.depthBuffer=r.depthBuffer,this.stencilBuffer=r.stencilBuffer,this.resolveDepthBuffer=r.resolveDepthBuffer,this.resolveStencilBuffer=r.resolveStencilBuffer,this.depthTexture=r.depthTexture,this.samples=r.samples}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}setSize(e,t,r=1){if(this.width!==e||this.height!==t||this.depth!==r){this.width=e,this.height=t,this.depth=r;for(let a=0,l=this.textures.length;a<l;a++)this.textures[a].image.width=e,this.textures[a].image.height=t,this.textures[a].image.depth=r;this.dispose()}this.viewport.set(0,0,e,t),this.scissor.set(0,0,e,t)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let r=0,a=e.textures.length;r<a;r++)this.textures[r]=e.textures[r].clone(),this.textures[r].isRenderTargetTexture=!0;const t=Object.assign({},e.texture.image);return this.texture.source=new X0(t),this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this}dispose(){this.dispatchEvent({type:"dispose"})}}class as extends cy{constructor(e=1,t=1,r={}){super(e,t,r),this.isWebGLRenderTarget=!0}}class Y0 extends zn{constructor(e=null,t=1,r=1,a=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:t,height:r,depth:a},this.magFilter=gi,this.minFilter=gi,this.wrapR=rs,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class uy extends zn{constructor(e=null,t=1,r=1,a=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:t,height:r,depth:a},this.magFilter=gi,this.minFilter=gi,this.wrapR=rs,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}class ia{constructor(e=0,t=0,r=0,a=1){this.isQuaternion=!0,this._x=e,this._y=t,this._z=r,this._w=a}static slerpFlat(e,t,r,a,l,u,d){let h=r[a+0],p=r[a+1],g=r[a+2],x=r[a+3];const _=l[u+0],S=l[u+1],E=l[u+2],w=l[u+3];if(d===0){e[t+0]=h,e[t+1]=p,e[t+2]=g,e[t+3]=x;return}if(d===1){e[t+0]=_,e[t+1]=S,e[t+2]=E,e[t+3]=w;return}if(x!==w||h!==_||p!==S||g!==E){let y=1-d;const v=h*_+p*S+g*E+x*w,P=v>=0?1:-1,D=1-v*v;if(D>Number.EPSILON){const F=Math.sqrt(D),I=Math.atan2(F,v*P);y=Math.sin(y*I)/F,d=Math.sin(d*I)/F}const R=d*P;if(h=h*y+_*R,p=p*y+S*R,g=g*y+E*R,x=x*y+w*R,y===1-d){const F=1/Math.sqrt(h*h+p*p+g*g+x*x);h*=F,p*=F,g*=F,x*=F}}e[t]=h,e[t+1]=p,e[t+2]=g,e[t+3]=x}static multiplyQuaternionsFlat(e,t,r,a,l,u){const d=r[a],h=r[a+1],p=r[a+2],g=r[a+3],x=l[u],_=l[u+1],S=l[u+2],E=l[u+3];return e[t]=d*E+g*x+h*S-p*_,e[t+1]=h*E+g*_+p*x-d*S,e[t+2]=p*E+g*S+d*_-h*x,e[t+3]=g*E-d*x-h*_-p*S,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,t,r,a){return this._x=e,this._y=t,this._z=r,this._w=a,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,t=!0){const r=e._x,a=e._y,l=e._z,u=e._order,d=Math.cos,h=Math.sin,p=d(r/2),g=d(a/2),x=d(l/2),_=h(r/2),S=h(a/2),E=h(l/2);switch(u){case"XYZ":this._x=_*g*x+p*S*E,this._y=p*S*x-_*g*E,this._z=p*g*E+_*S*x,this._w=p*g*x-_*S*E;break;case"YXZ":this._x=_*g*x+p*S*E,this._y=p*S*x-_*g*E,this._z=p*g*E-_*S*x,this._w=p*g*x+_*S*E;break;case"ZXY":this._x=_*g*x-p*S*E,this._y=p*S*x+_*g*E,this._z=p*g*E+_*S*x,this._w=p*g*x-_*S*E;break;case"ZYX":this._x=_*g*x-p*S*E,this._y=p*S*x+_*g*E,this._z=p*g*E-_*S*x,this._w=p*g*x+_*S*E;break;case"YZX":this._x=_*g*x+p*S*E,this._y=p*S*x+_*g*E,this._z=p*g*E-_*S*x,this._w=p*g*x-_*S*E;break;case"XZY":this._x=_*g*x-p*S*E,this._y=p*S*x-_*g*E,this._z=p*g*E+_*S*x,this._w=p*g*x+_*S*E;break;default:console.warn("THREE.Quaternion: .setFromEuler() encountered an unknown order: "+u)}return t===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,t){const r=t/2,a=Math.sin(r);return this._x=e.x*a,this._y=e.y*a,this._z=e.z*a,this._w=Math.cos(r),this._onChangeCallback(),this}setFromRotationMatrix(e){const t=e.elements,r=t[0],a=t[4],l=t[8],u=t[1],d=t[5],h=t[9],p=t[2],g=t[6],x=t[10],_=r+d+x;if(_>0){const S=.5/Math.sqrt(_+1);this._w=.25/S,this._x=(g-h)*S,this._y=(l-p)*S,this._z=(u-a)*S}else if(r>d&&r>x){const S=2*Math.sqrt(1+r-d-x);this._w=(g-h)/S,this._x=.25*S,this._y=(a+u)/S,this._z=(l+p)/S}else if(d>x){const S=2*Math.sqrt(1+d-r-x);this._w=(l-p)/S,this._x=(a+u)/S,this._y=.25*S,this._z=(h+g)/S}else{const S=2*Math.sqrt(1+x-r-d);this._w=(u-a)/S,this._x=(l+p)/S,this._y=(h+g)/S,this._z=.25*S}return this._onChangeCallback(),this}setFromUnitVectors(e,t){let r=e.dot(t)+1;return r<Number.EPSILON?(r=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=r):(this._x=0,this._y=-e.z,this._z=e.y,this._w=r)):(this._x=e.y*t.z-e.z*t.y,this._y=e.z*t.x-e.x*t.z,this._z=e.x*t.y-e.y*t.x,this._w=r),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(vt(this.dot(e),-1,1)))}rotateTowards(e,t){const r=this.angleTo(e);if(r===0)return this;const a=Math.min(1,t/r);return this.slerp(e,a),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,t){const r=e._x,a=e._y,l=e._z,u=e._w,d=t._x,h=t._y,p=t._z,g=t._w;return this._x=r*g+u*d+a*p-l*h,this._y=a*g+u*h+l*d-r*p,this._z=l*g+u*p+r*h-a*d,this._w=u*g-r*d-a*h-l*p,this._onChangeCallback(),this}slerp(e,t){if(t===0)return this;if(t===1)return this.copy(e);const r=this._x,a=this._y,l=this._z,u=this._w;let d=u*e._w+r*e._x+a*e._y+l*e._z;if(d<0?(this._w=-e._w,this._x=-e._x,this._y=-e._y,this._z=-e._z,d=-d):this.copy(e),d>=1)return this._w=u,this._x=r,this._y=a,this._z=l,this;const h=1-d*d;if(h<=Number.EPSILON){const S=1-t;return this._w=S*u+t*this._w,this._x=S*r+t*this._x,this._y=S*a+t*this._y,this._z=S*l+t*this._z,this.normalize(),this}const p=Math.sqrt(h),g=Math.atan2(p,d),x=Math.sin((1-t)*g)/p,_=Math.sin(t*g)/p;return this._w=u*x+this._w*_,this._x=r*x+this._x*_,this._y=a*x+this._y*_,this._z=l*x+this._z*_,this._onChangeCallback(),this}slerpQuaternions(e,t,r){return this.copy(e).slerp(t,r)}random(){const e=2*Math.PI*Math.random(),t=2*Math.PI*Math.random(),r=Math.random(),a=Math.sqrt(1-r),l=Math.sqrt(r);return this.set(a*Math.sin(e),a*Math.cos(e),l*Math.sin(t),l*Math.cos(t))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,t=0){return this._x=e[t],this._y=e[t+1],this._z=e[t+2],this._w=e[t+3],this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._w,e}fromBufferAttribute(e,t){return this._x=e.getX(t),this._y=e.getY(t),this._z=e.getZ(t),this._w=e.getW(t),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}class K{constructor(e=0,t=0,r=0){K.prototype.isVector3=!0,this.x=e,this.y=t,this.z=r}set(e,t,r){return r===void 0&&(r=this.z),this.x=e,this.y=t,this.z=r,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,t){switch(e){case 0:this.x=t;break;case 1:this.y=t;break;case 2:this.z=t;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,t){return this.x=e.x+t.x,this.y=e.y+t.y,this.z=e.z+t.z,this}addScaledVector(e,t){return this.x+=e.x*t,this.y+=e.y*t,this.z+=e.z*t,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,t){return this.x=e.x-t.x,this.y=e.y-t.y,this.z=e.z-t.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,t){return this.x=e.x*t.x,this.y=e.y*t.y,this.z=e.z*t.z,this}applyEuler(e){return this.applyQuaternion(Mm.setFromEuler(e))}applyAxisAngle(e,t){return this.applyQuaternion(Mm.setFromAxisAngle(e,t))}applyMatrix3(e){const t=this.x,r=this.y,a=this.z,l=e.elements;return this.x=l[0]*t+l[3]*r+l[6]*a,this.y=l[1]*t+l[4]*r+l[7]*a,this.z=l[2]*t+l[5]*r+l[8]*a,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const t=this.x,r=this.y,a=this.z,l=e.elements,u=1/(l[3]*t+l[7]*r+l[11]*a+l[15]);return this.x=(l[0]*t+l[4]*r+l[8]*a+l[12])*u,this.y=(l[1]*t+l[5]*r+l[9]*a+l[13])*u,this.z=(l[2]*t+l[6]*r+l[10]*a+l[14])*u,this}applyQuaternion(e){const t=this.x,r=this.y,a=this.z,l=e.x,u=e.y,d=e.z,h=e.w,p=2*(u*a-d*r),g=2*(d*t-l*a),x=2*(l*r-u*t);return this.x=t+h*p+u*x-d*g,this.y=r+h*g+d*p-l*x,this.z=a+h*x+l*g-u*p,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const t=this.x,r=this.y,a=this.z,l=e.elements;return this.x=l[0]*t+l[4]*r+l[8]*a,this.y=l[1]*t+l[5]*r+l[9]*a,this.z=l[2]*t+l[6]*r+l[10]*a,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,t){return this.x=vt(this.x,e.x,t.x),this.y=vt(this.y,e.y,t.y),this.z=vt(this.z,e.z,t.z),this}clampScalar(e,t){return this.x=vt(this.x,e,t),this.y=vt(this.y,e,t),this.z=vt(this.z,e,t),this}clampLength(e,t){const r=this.length();return this.divideScalar(r||1).multiplyScalar(vt(r,e,t))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,t){return this.x+=(e.x-this.x)*t,this.y+=(e.y-this.y)*t,this.z+=(e.z-this.z)*t,this}lerpVectors(e,t,r){return this.x=e.x+(t.x-e.x)*r,this.y=e.y+(t.y-e.y)*r,this.z=e.z+(t.z-e.z)*r,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,t){const r=e.x,a=e.y,l=e.z,u=t.x,d=t.y,h=t.z;return this.x=a*h-l*d,this.y=l*u-r*h,this.z=r*d-a*u,this}projectOnVector(e){const t=e.lengthSq();if(t===0)return this.set(0,0,0);const r=e.dot(this)/t;return this.copy(e).multiplyScalar(r)}projectOnPlane(e){return Wu.copy(this).projectOnVector(e),this.sub(Wu)}reflect(e){return this.sub(Wu.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const t=Math.sqrt(this.lengthSq()*e.lengthSq());if(t===0)return Math.PI/2;const r=this.dot(e)/t;return Math.acos(vt(r,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const t=this.x-e.x,r=this.y-e.y,a=this.z-e.z;return t*t+r*r+a*a}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,t,r){const a=Math.sin(t)*e;return this.x=a*Math.sin(r),this.y=Math.cos(t)*e,this.z=a*Math.cos(r),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,t,r){return this.x=e*Math.sin(t),this.y=r,this.z=e*Math.cos(t),this}setFromMatrixPosition(e){const t=e.elements;return this.x=t[12],this.y=t[13],this.z=t[14],this}setFromMatrixScale(e){const t=this.setFromMatrixColumn(e,0).length(),r=this.setFromMatrixColumn(e,1).length(),a=this.setFromMatrixColumn(e,2).length();return this.x=t,this.y=r,this.z=a,this}setFromMatrixColumn(e,t){return this.fromArray(e.elements,t*4)}setFromMatrix3Column(e,t){return this.fromArray(e.elements,t*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,t=0){return this.x=e[t],this.y=e[t+1],this.z=e[t+2],this}toArray(e=[],t=0){return e[t]=this.x,e[t+1]=this.y,e[t+2]=this.z,e}fromBufferAttribute(e,t){return this.x=e.getX(t),this.y=e.getY(t),this.z=e.getZ(t),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,t=Math.random()*2-1,r=Math.sqrt(1-t*t);return this.x=r*Math.cos(e),this.y=t,this.z=r*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}}const Wu=new K,Mm=new ia;class ra{constructor(e=new K(1/0,1/0,1/0),t=new K(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=t}set(e,t){return this.min.copy(e),this.max.copy(t),this}setFromArray(e){this.makeEmpty();for(let t=0,r=e.length;t<r;t+=3)this.expandByPoint(di.fromArray(e,t));return this}setFromBufferAttribute(e){this.makeEmpty();for(let t=0,r=e.count;t<r;t++)this.expandByPoint(di.fromBufferAttribute(e,t));return this}setFromPoints(e){this.makeEmpty();for(let t=0,r=e.length;t<r;t++)this.expandByPoint(e[t]);return this}setFromCenterAndSize(e,t){const r=di.copy(t).multiplyScalar(.5);return this.min.copy(e).sub(r),this.max.copy(e).add(r),this}setFromObject(e,t=!1){return this.makeEmpty(),this.expandByObject(e,t)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,t=!1){e.updateWorldMatrix(!1,!1);const r=e.geometry;if(r!==void 0){const l=r.getAttribute("position");if(t===!0&&l!==void 0&&e.isInstancedMesh!==!0)for(let u=0,d=l.count;u<d;u++)e.isMesh===!0?e.getVertexPosition(u,di):di.fromBufferAttribute(l,u),di.applyMatrix4(e.matrixWorld),this.expandByPoint(di);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),hl.copy(e.boundingBox)):(r.boundingBox===null&&r.computeBoundingBox(),hl.copy(r.boundingBox)),hl.applyMatrix4(e.matrixWorld),this.union(hl)}const a=e.children;for(let l=0,u=a.length;l<u;l++)this.expandByObject(a[l],t);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,t){return t.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,di),di.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let t,r;return e.normal.x>0?(t=e.normal.x*this.min.x,r=e.normal.x*this.max.x):(t=e.normal.x*this.max.x,r=e.normal.x*this.min.x),e.normal.y>0?(t+=e.normal.y*this.min.y,r+=e.normal.y*this.max.y):(t+=e.normal.y*this.max.y,r+=e.normal.y*this.min.y),e.normal.z>0?(t+=e.normal.z*this.min.z,r+=e.normal.z*this.max.z):(t+=e.normal.z*this.max.z,r+=e.normal.z*this.min.z),t<=-e.constant&&r>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(jo),pl.subVectors(this.max,jo),Is.subVectors(e.a,jo),Us.subVectors(e.b,jo),Fs.subVectors(e.c,jo),_r.subVectors(Us,Is),yr.subVectors(Fs,Us),$r.subVectors(Is,Fs);let t=[0,-_r.z,_r.y,0,-yr.z,yr.y,0,-$r.z,$r.y,_r.z,0,-_r.x,yr.z,0,-yr.x,$r.z,0,-$r.x,-_r.y,_r.x,0,-yr.y,yr.x,0,-$r.y,$r.x,0];return!Xu(t,Is,Us,Fs,pl)||(t=[1,0,0,0,1,0,0,0,1],!Xu(t,Is,Us,Fs,pl))?!1:(ml.crossVectors(_r,yr),t=[ml.x,ml.y,ml.z],Xu(t,Is,Us,Fs,pl))}clampPoint(e,t){return t.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,di).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(di).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(ki[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),ki[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),ki[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),ki[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),ki[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),ki[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),ki[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),ki[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(ki),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}}const ki=[new K,new K,new K,new K,new K,new K,new K,new K],di=new K,hl=new ra,Is=new K,Us=new K,Fs=new K,_r=new K,yr=new K,$r=new K,jo=new K,pl=new K,ml=new K,qr=new K;function Xu(s,e,t,r,a){for(let l=0,u=s.length-3;l<=u;l+=3){qr.fromArray(s,l);const d=a.x*Math.abs(qr.x)+a.y*Math.abs(qr.y)+a.z*Math.abs(qr.z),h=e.dot(qr),p=t.dot(qr),g=r.dot(qr);if(Math.max(-Math.max(h,p,g),Math.min(h,p,g))>d)return!1}return!0}const dy=new ra,Wo=new K,Yu=new K;class ic{constructor(e=new K,t=-1){this.isSphere=!0,this.center=e,this.radius=t}set(e,t){return this.center.copy(e),this.radius=t,this}setFromPoints(e,t){const r=this.center;t!==void 0?r.copy(t):dy.setFromPoints(e).getCenter(r);let a=0;for(let l=0,u=e.length;l<u;l++)a=Math.max(a,r.distanceToSquared(e[l]));return this.radius=Math.sqrt(a),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const t=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=t*t}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,t){const r=this.center.distanceToSquared(e);return t.copy(e),r>this.radius*this.radius&&(t.sub(this.center).normalize(),t.multiplyScalar(this.radius).add(this.center)),t}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;Wo.subVectors(e,this.center);const t=Wo.lengthSq();if(t>this.radius*this.radius){const r=Math.sqrt(t),a=(r-this.radius)*.5;this.center.addScaledVector(Wo,a/r),this.radius+=a}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(Yu.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(Wo.copy(e.center).add(Yu)),this.expandByPoint(Wo.copy(e.center).sub(Yu))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}}const Oi=new K,$u=new K,gl=new K,Sr=new K,qu=new K,vl=new K,Ku=new K;class $0{constructor(e=new K,t=new K(0,0,-1)){this.origin=e,this.direction=t}set(e,t){return this.origin.copy(e),this.direction.copy(t),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,t){return t.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,Oi)),this}closestPointToPoint(e,t){t.subVectors(e,this.origin);const r=t.dot(this.direction);return r<0?t.copy(this.origin):t.copy(this.origin).addScaledVector(this.direction,r)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const t=Oi.subVectors(e,this.origin).dot(this.direction);return t<0?this.origin.distanceToSquared(e):(Oi.copy(this.origin).addScaledVector(this.direction,t),Oi.distanceToSquared(e))}distanceSqToSegment(e,t,r,a){$u.copy(e).add(t).multiplyScalar(.5),gl.copy(t).sub(e).normalize(),Sr.copy(this.origin).sub($u);const l=e.distanceTo(t)*.5,u=-this.direction.dot(gl),d=Sr.dot(this.direction),h=-Sr.dot(gl),p=Sr.lengthSq(),g=Math.abs(1-u*u);let x,_,S,E;if(g>0)if(x=u*h-d,_=u*d-h,E=l*g,x>=0)if(_>=-E)if(_<=E){const w=1/g;x*=w,_*=w,S=x*(x+u*_+2*d)+_*(u*x+_+2*h)+p}else _=l,x=Math.max(0,-(u*_+d)),S=-x*x+_*(_+2*h)+p;else _=-l,x=Math.max(0,-(u*_+d)),S=-x*x+_*(_+2*h)+p;else _<=-E?(x=Math.max(0,-(-u*l+d)),_=x>0?-l:Math.min(Math.max(-l,-h),l),S=-x*x+_*(_+2*h)+p):_<=E?(x=0,_=Math.min(Math.max(-l,-h),l),S=_*(_+2*h)+p):(x=Math.max(0,-(u*l+d)),_=x>0?l:Math.min(Math.max(-l,-h),l),S=-x*x+_*(_+2*h)+p);else _=u>0?-l:l,x=Math.max(0,-(u*_+d)),S=-x*x+_*(_+2*h)+p;return r&&r.copy(this.origin).addScaledVector(this.direction,x),a&&a.copy($u).addScaledVector(gl,_),S}intersectSphere(e,t){Oi.subVectors(e.center,this.origin);const r=Oi.dot(this.direction),a=Oi.dot(Oi)-r*r,l=e.radius*e.radius;if(a>l)return null;const u=Math.sqrt(l-a),d=r-u,h=r+u;return h<0?null:d<0?this.at(h,t):this.at(d,t)}intersectsSphere(e){return this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const t=e.normal.dot(this.direction);if(t===0)return e.distanceToPoint(this.origin)===0?0:null;const r=-(this.origin.dot(e.normal)+e.constant)/t;return r>=0?r:null}intersectPlane(e,t){const r=this.distanceToPlane(e);return r===null?null:this.at(r,t)}intersectsPlane(e){const t=e.distanceToPoint(this.origin);return t===0||e.normal.dot(this.direction)*t<0}intersectBox(e,t){let r,a,l,u,d,h;const p=1/this.direction.x,g=1/this.direction.y,x=1/this.direction.z,_=this.origin;return p>=0?(r=(e.min.x-_.x)*p,a=(e.max.x-_.x)*p):(r=(e.max.x-_.x)*p,a=(e.min.x-_.x)*p),g>=0?(l=(e.min.y-_.y)*g,u=(e.max.y-_.y)*g):(l=(e.max.y-_.y)*g,u=(e.min.y-_.y)*g),r>u||l>a||((l>r||isNaN(r))&&(r=l),(u<a||isNaN(a))&&(a=u),x>=0?(d=(e.min.z-_.z)*x,h=(e.max.z-_.z)*x):(d=(e.max.z-_.z)*x,h=(e.min.z-_.z)*x),r>h||d>a)||((d>r||r!==r)&&(r=d),(h<a||a!==a)&&(a=h),a<0)?null:this.at(r>=0?r:a,t)}intersectsBox(e){return this.intersectBox(e,Oi)!==null}intersectTriangle(e,t,r,a,l){qu.subVectors(t,e),vl.subVectors(r,e),Ku.crossVectors(qu,vl);let u=this.direction.dot(Ku),d;if(u>0){if(a)return null;d=1}else if(u<0)d=-1,u=-u;else return null;Sr.subVectors(this.origin,e);const h=d*this.direction.dot(vl.crossVectors(Sr,vl));if(h<0)return null;const p=d*this.direction.dot(qu.cross(Sr));if(p<0||h+p>u)return null;const g=-d*Sr.dot(Ku);return g<0?null:this.at(g/u,l)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class Vt{constructor(e,t,r,a,l,u,d,h,p,g,x,_,S,E,w,y){Vt.prototype.isMatrix4=!0,this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,t,r,a,l,u,d,h,p,g,x,_,S,E,w,y)}set(e,t,r,a,l,u,d,h,p,g,x,_,S,E,w,y){const v=this.elements;return v[0]=e,v[4]=t,v[8]=r,v[12]=a,v[1]=l,v[5]=u,v[9]=d,v[13]=h,v[2]=p,v[6]=g,v[10]=x,v[14]=_,v[3]=S,v[7]=E,v[11]=w,v[15]=y,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Vt().fromArray(this.elements)}copy(e){const t=this.elements,r=e.elements;return t[0]=r[0],t[1]=r[1],t[2]=r[2],t[3]=r[3],t[4]=r[4],t[5]=r[5],t[6]=r[6],t[7]=r[7],t[8]=r[8],t[9]=r[9],t[10]=r[10],t[11]=r[11],t[12]=r[12],t[13]=r[13],t[14]=r[14],t[15]=r[15],this}copyPosition(e){const t=this.elements,r=e.elements;return t[12]=r[12],t[13]=r[13],t[14]=r[14],this}setFromMatrix3(e){const t=e.elements;return this.set(t[0],t[3],t[6],0,t[1],t[4],t[7],0,t[2],t[5],t[8],0,0,0,0,1),this}extractBasis(e,t,r){return e.setFromMatrixColumn(this,0),t.setFromMatrixColumn(this,1),r.setFromMatrixColumn(this,2),this}makeBasis(e,t,r){return this.set(e.x,t.x,r.x,0,e.y,t.y,r.y,0,e.z,t.z,r.z,0,0,0,0,1),this}extractRotation(e){const t=this.elements,r=e.elements,a=1/ks.setFromMatrixColumn(e,0).length(),l=1/ks.setFromMatrixColumn(e,1).length(),u=1/ks.setFromMatrixColumn(e,2).length();return t[0]=r[0]*a,t[1]=r[1]*a,t[2]=r[2]*a,t[3]=0,t[4]=r[4]*l,t[5]=r[5]*l,t[6]=r[6]*l,t[7]=0,t[8]=r[8]*u,t[9]=r[9]*u,t[10]=r[10]*u,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromEuler(e){const t=this.elements,r=e.x,a=e.y,l=e.z,u=Math.cos(r),d=Math.sin(r),h=Math.cos(a),p=Math.sin(a),g=Math.cos(l),x=Math.sin(l);if(e.order==="XYZ"){const _=u*g,S=u*x,E=d*g,w=d*x;t[0]=h*g,t[4]=-h*x,t[8]=p,t[1]=S+E*p,t[5]=_-w*p,t[9]=-d*h,t[2]=w-_*p,t[6]=E+S*p,t[10]=u*h}else if(e.order==="YXZ"){const _=h*g,S=h*x,E=p*g,w=p*x;t[0]=_+w*d,t[4]=E*d-S,t[8]=u*p,t[1]=u*x,t[5]=u*g,t[9]=-d,t[2]=S*d-E,t[6]=w+_*d,t[10]=u*h}else if(e.order==="ZXY"){const _=h*g,S=h*x,E=p*g,w=p*x;t[0]=_-w*d,t[4]=-u*x,t[8]=E+S*d,t[1]=S+E*d,t[5]=u*g,t[9]=w-_*d,t[2]=-u*p,t[6]=d,t[10]=u*h}else if(e.order==="ZYX"){const _=u*g,S=u*x,E=d*g,w=d*x;t[0]=h*g,t[4]=E*p-S,t[8]=_*p+w,t[1]=h*x,t[5]=w*p+_,t[9]=S*p-E,t[2]=-p,t[6]=d*h,t[10]=u*h}else if(e.order==="YZX"){const _=u*h,S=u*p,E=d*h,w=d*p;t[0]=h*g,t[4]=w-_*x,t[8]=E*x+S,t[1]=x,t[5]=u*g,t[9]=-d*g,t[2]=-p*g,t[6]=S*x+E,t[10]=_-w*x}else if(e.order==="XZY"){const _=u*h,S=u*p,E=d*h,w=d*p;t[0]=h*g,t[4]=-x,t[8]=p*g,t[1]=_*x+w,t[5]=u*g,t[9]=S*x-E,t[2]=E*x-S,t[6]=d*g,t[10]=w*x+_}return t[3]=0,t[7]=0,t[11]=0,t[12]=0,t[13]=0,t[14]=0,t[15]=1,this}makeRotationFromQuaternion(e){return this.compose(fy,e,hy)}lookAt(e,t,r){const a=this.elements;return jn.subVectors(e,t),jn.lengthSq()===0&&(jn.z=1),jn.normalize(),Mr.crossVectors(r,jn),Mr.lengthSq()===0&&(Math.abs(r.z)===1?jn.x+=1e-4:jn.z+=1e-4,jn.normalize(),Mr.crossVectors(r,jn)),Mr.normalize(),xl.crossVectors(jn,Mr),a[0]=Mr.x,a[4]=xl.x,a[8]=jn.x,a[1]=Mr.y,a[5]=xl.y,a[9]=jn.y,a[2]=Mr.z,a[6]=xl.z,a[10]=jn.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,t){const r=e.elements,a=t.elements,l=this.elements,u=r[0],d=r[4],h=r[8],p=r[12],g=r[1],x=r[5],_=r[9],S=r[13],E=r[2],w=r[6],y=r[10],v=r[14],P=r[3],D=r[7],R=r[11],F=r[15],I=a[0],k=a[4],j=a[8],N=a[12],A=a[1],V=a[5],B=a[9],Y=a[13],ee=a[2],ce=a[6],W=a[10],J=a[14],O=a[3],ae=a[7],se=a[11],z=a[15];return l[0]=u*I+d*A+h*ee+p*O,l[4]=u*k+d*V+h*ce+p*ae,l[8]=u*j+d*B+h*W+p*se,l[12]=u*N+d*Y+h*J+p*z,l[1]=g*I+x*A+_*ee+S*O,l[5]=g*k+x*V+_*ce+S*ae,l[9]=g*j+x*B+_*W+S*se,l[13]=g*N+x*Y+_*J+S*z,l[2]=E*I+w*A+y*ee+v*O,l[6]=E*k+w*V+y*ce+v*ae,l[10]=E*j+w*B+y*W+v*se,l[14]=E*N+w*Y+y*J+v*z,l[3]=P*I+D*A+R*ee+F*O,l[7]=P*k+D*V+R*ce+F*ae,l[11]=P*j+D*B+R*W+F*se,l[15]=P*N+D*Y+R*J+F*z,this}multiplyScalar(e){const t=this.elements;return t[0]*=e,t[4]*=e,t[8]*=e,t[12]*=e,t[1]*=e,t[5]*=e,t[9]*=e,t[13]*=e,t[2]*=e,t[6]*=e,t[10]*=e,t[14]*=e,t[3]*=e,t[7]*=e,t[11]*=e,t[15]*=e,this}determinant(){const e=this.elements,t=e[0],r=e[4],a=e[8],l=e[12],u=e[1],d=e[5],h=e[9],p=e[13],g=e[2],x=e[6],_=e[10],S=e[14],E=e[3],w=e[7],y=e[11],v=e[15];return E*(+l*h*x-a*p*x-l*d*_+r*p*_+a*d*S-r*h*S)+w*(+t*h*S-t*p*_+l*u*_-a*u*S+a*p*g-l*h*g)+y*(+t*p*x-t*d*S-l*u*x+r*u*S+l*d*g-r*p*g)+v*(-a*d*g-t*h*x+t*d*_+a*u*x-r*u*_+r*h*g)}transpose(){const e=this.elements;let t;return t=e[1],e[1]=e[4],e[4]=t,t=e[2],e[2]=e[8],e[8]=t,t=e[6],e[6]=e[9],e[9]=t,t=e[3],e[3]=e[12],e[12]=t,t=e[7],e[7]=e[13],e[13]=t,t=e[11],e[11]=e[14],e[14]=t,this}setPosition(e,t,r){const a=this.elements;return e.isVector3?(a[12]=e.x,a[13]=e.y,a[14]=e.z):(a[12]=e,a[13]=t,a[14]=r),this}invert(){const e=this.elements,t=e[0],r=e[1],a=e[2],l=e[3],u=e[4],d=e[5],h=e[6],p=e[7],g=e[8],x=e[9],_=e[10],S=e[11],E=e[12],w=e[13],y=e[14],v=e[15],P=x*y*p-w*_*p+w*h*S-d*y*S-x*h*v+d*_*v,D=E*_*p-g*y*p-E*h*S+u*y*S+g*h*v-u*_*v,R=g*w*p-E*x*p+E*d*S-u*w*S-g*d*v+u*x*v,F=E*x*h-g*w*h-E*d*_+u*w*_+g*d*y-u*x*y,I=t*P+r*D+a*R+l*F;if(I===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const k=1/I;return e[0]=P*k,e[1]=(w*_*l-x*y*l-w*a*S+r*y*S+x*a*v-r*_*v)*k,e[2]=(d*y*l-w*h*l+w*a*p-r*y*p-d*a*v+r*h*v)*k,e[3]=(x*h*l-d*_*l-x*a*p+r*_*p+d*a*S-r*h*S)*k,e[4]=D*k,e[5]=(g*y*l-E*_*l+E*a*S-t*y*S-g*a*v+t*_*v)*k,e[6]=(E*h*l-u*y*l-E*a*p+t*y*p+u*a*v-t*h*v)*k,e[7]=(u*_*l-g*h*l+g*a*p-t*_*p-u*a*S+t*h*S)*k,e[8]=R*k,e[9]=(E*x*l-g*w*l-E*r*S+t*w*S+g*r*v-t*x*v)*k,e[10]=(u*w*l-E*d*l+E*r*p-t*w*p-u*r*v+t*d*v)*k,e[11]=(g*d*l-u*x*l-g*r*p+t*x*p+u*r*S-t*d*S)*k,e[12]=F*k,e[13]=(g*w*a-E*x*a+E*r*_-t*w*_-g*r*y+t*x*y)*k,e[14]=(E*d*a-u*w*a-E*r*h+t*w*h+u*r*y-t*d*y)*k,e[15]=(u*x*a-g*d*a+g*r*h-t*x*h-u*r*_+t*d*_)*k,this}scale(e){const t=this.elements,r=e.x,a=e.y,l=e.z;return t[0]*=r,t[4]*=a,t[8]*=l,t[1]*=r,t[5]*=a,t[9]*=l,t[2]*=r,t[6]*=a,t[10]*=l,t[3]*=r,t[7]*=a,t[11]*=l,this}getMaxScaleOnAxis(){const e=this.elements,t=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],r=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],a=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(t,r,a))}makeTranslation(e,t,r){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,t,0,0,1,r,0,0,0,1),this}makeRotationX(e){const t=Math.cos(e),r=Math.sin(e);return this.set(1,0,0,0,0,t,-r,0,0,r,t,0,0,0,0,1),this}makeRotationY(e){const t=Math.cos(e),r=Math.sin(e);return this.set(t,0,r,0,0,1,0,0,-r,0,t,0,0,0,0,1),this}makeRotationZ(e){const t=Math.cos(e),r=Math.sin(e);return this.set(t,-r,0,0,r,t,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,t){const r=Math.cos(t),a=Math.sin(t),l=1-r,u=e.x,d=e.y,h=e.z,p=l*u,g=l*d;return this.set(p*u+r,p*d-a*h,p*h+a*d,0,p*d+a*h,g*d+r,g*h-a*u,0,p*h-a*d,g*h+a*u,l*h*h+r,0,0,0,0,1),this}makeScale(e,t,r){return this.set(e,0,0,0,0,t,0,0,0,0,r,0,0,0,0,1),this}makeShear(e,t,r,a,l,u){return this.set(1,r,l,0,e,1,u,0,t,a,1,0,0,0,0,1),this}compose(e,t,r){const a=this.elements,l=t._x,u=t._y,d=t._z,h=t._w,p=l+l,g=u+u,x=d+d,_=l*p,S=l*g,E=l*x,w=u*g,y=u*x,v=d*x,P=h*p,D=h*g,R=h*x,F=r.x,I=r.y,k=r.z;return a[0]=(1-(w+v))*F,a[1]=(S+R)*F,a[2]=(E-D)*F,a[3]=0,a[4]=(S-R)*I,a[5]=(1-(_+v))*I,a[6]=(y+P)*I,a[7]=0,a[8]=(E+D)*k,a[9]=(y-P)*k,a[10]=(1-(_+w))*k,a[11]=0,a[12]=e.x,a[13]=e.y,a[14]=e.z,a[15]=1,this}decompose(e,t,r){const a=this.elements;let l=ks.set(a[0],a[1],a[2]).length();const u=ks.set(a[4],a[5],a[6]).length(),d=ks.set(a[8],a[9],a[10]).length();this.determinant()<0&&(l=-l),e.x=a[12],e.y=a[13],e.z=a[14],fi.copy(this);const p=1/l,g=1/u,x=1/d;return fi.elements[0]*=p,fi.elements[1]*=p,fi.elements[2]*=p,fi.elements[4]*=g,fi.elements[5]*=g,fi.elements[6]*=g,fi.elements[8]*=x,fi.elements[9]*=x,fi.elements[10]*=x,t.setFromRotationMatrix(fi),r.x=l,r.y=u,r.z=d,this}makePerspective(e,t,r,a,l,u,d=Xi){const h=this.elements,p=2*l/(t-e),g=2*l/(r-a),x=(t+e)/(t-e),_=(r+a)/(r-a);let S,E;if(d===Xi)S=-(u+l)/(u-l),E=-2*u*l/(u-l);else if(d===ql)S=-u/(u-l),E=-u*l/(u-l);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+d);return h[0]=p,h[4]=0,h[8]=x,h[12]=0,h[1]=0,h[5]=g,h[9]=_,h[13]=0,h[2]=0,h[6]=0,h[10]=S,h[14]=E,h[3]=0,h[7]=0,h[11]=-1,h[15]=0,this}makeOrthographic(e,t,r,a,l,u,d=Xi){const h=this.elements,p=1/(t-e),g=1/(r-a),x=1/(u-l),_=(t+e)*p,S=(r+a)*g;let E,w;if(d===Xi)E=(u+l)*x,w=-2*x;else if(d===ql)E=l*x,w=-1*x;else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+d);return h[0]=2*p,h[4]=0,h[8]=0,h[12]=-_,h[1]=0,h[5]=2*g,h[9]=0,h[13]=-S,h[2]=0,h[6]=0,h[10]=w,h[14]=-E,h[3]=0,h[7]=0,h[11]=0,h[15]=1,this}equals(e){const t=this.elements,r=e.elements;for(let a=0;a<16;a++)if(t[a]!==r[a])return!1;return!0}fromArray(e,t=0){for(let r=0;r<16;r++)this.elements[r]=e[r+t];return this}toArray(e=[],t=0){const r=this.elements;return e[t]=r[0],e[t+1]=r[1],e[t+2]=r[2],e[t+3]=r[3],e[t+4]=r[4],e[t+5]=r[5],e[t+6]=r[6],e[t+7]=r[7],e[t+8]=r[8],e[t+9]=r[9],e[t+10]=r[10],e[t+11]=r[11],e[t+12]=r[12],e[t+13]=r[13],e[t+14]=r[14],e[t+15]=r[15],e}}const ks=new K,fi=new Vt,fy=new K(0,0,0),hy=new K(1,1,1),Mr=new K,xl=new K,jn=new K,Em=new Vt,wm=new ia;class Ti{constructor(e=0,t=0,r=0,a=Ti.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=t,this._z=r,this._order=a}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,t,r,a=this._order){return this._x=e,this._y=t,this._z=r,this._order=a,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,t=this._order,r=!0){const a=e.elements,l=a[0],u=a[4],d=a[8],h=a[1],p=a[5],g=a[9],x=a[2],_=a[6],S=a[10];switch(t){case"XYZ":this._y=Math.asin(vt(d,-1,1)),Math.abs(d)<.9999999?(this._x=Math.atan2(-g,S),this._z=Math.atan2(-u,l)):(this._x=Math.atan2(_,p),this._z=0);break;case"YXZ":this._x=Math.asin(-vt(g,-1,1)),Math.abs(g)<.9999999?(this._y=Math.atan2(d,S),this._z=Math.atan2(h,p)):(this._y=Math.atan2(-x,l),this._z=0);break;case"ZXY":this._x=Math.asin(vt(_,-1,1)),Math.abs(_)<.9999999?(this._y=Math.atan2(-x,S),this._z=Math.atan2(-u,p)):(this._y=0,this._z=Math.atan2(h,l));break;case"ZYX":this._y=Math.asin(-vt(x,-1,1)),Math.abs(x)<.9999999?(this._x=Math.atan2(_,S),this._z=Math.atan2(h,l)):(this._x=0,this._z=Math.atan2(-u,p));break;case"YZX":this._z=Math.asin(vt(h,-1,1)),Math.abs(h)<.9999999?(this._x=Math.atan2(-g,p),this._y=Math.atan2(-x,l)):(this._x=0,this._y=Math.atan2(d,S));break;case"XZY":this._z=Math.asin(-vt(u,-1,1)),Math.abs(u)<.9999999?(this._x=Math.atan2(_,p),this._y=Math.atan2(d,l)):(this._x=Math.atan2(-g,S),this._y=0);break;default:console.warn("THREE.Euler: .setFromRotationMatrix() encountered an unknown order: "+t)}return this._order=t,r===!0&&this._onChangeCallback(),this}setFromQuaternion(e,t,r){return Em.makeRotationFromQuaternion(e),this.setFromRotationMatrix(Em,t,r)}setFromVector3(e,t=this._order){return this.set(e.x,e.y,e.z,t)}reorder(e){return wm.setFromEuler(this),this.setFromQuaternion(wm,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],t=0){return e[t]=this._x,e[t+1]=this._y,e[t+2]=this._z,e[t+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}Ti.DEFAULT_ORDER="XYZ";class q0{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let py=0;const Tm=new K,Os=new ia,zi=new Vt,_l=new K,Xo=new K,my=new K,gy=new ia,bm=new K(1,0,0),Am=new K(0,1,0),Cm=new K(0,0,1),Rm={type:"added"},vy={type:"removed"},zs={type:"childadded",child:null},Zu={type:"childremoved",child:null};class un extends ao{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:py++}),this.uuid=lo(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=un.DEFAULT_UP.clone();const e=new K,t=new Ti,r=new ia,a=new K(1,1,1);function l(){r.setFromEuler(t,!1)}function u(){t.setFromQuaternion(r,void 0,!1)}t._onChange(l),r._onChange(u),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:t},quaternion:{configurable:!0,enumerable:!0,value:r},scale:{configurable:!0,enumerable:!0,value:a},modelViewMatrix:{value:new Vt},normalMatrix:{value:new ht}}),this.matrix=new Vt,this.matrixWorld=new Vt,this.matrixAutoUpdate=un.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=un.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new q0,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.userData={}}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,t){this.quaternion.setFromAxisAngle(e,t)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,t){return Os.setFromAxisAngle(e,t),this.quaternion.multiply(Os),this}rotateOnWorldAxis(e,t){return Os.setFromAxisAngle(e,t),this.quaternion.premultiply(Os),this}rotateX(e){return this.rotateOnAxis(bm,e)}rotateY(e){return this.rotateOnAxis(Am,e)}rotateZ(e){return this.rotateOnAxis(Cm,e)}translateOnAxis(e,t){return Tm.copy(e).applyQuaternion(this.quaternion),this.position.add(Tm.multiplyScalar(t)),this}translateX(e){return this.translateOnAxis(bm,e)}translateY(e){return this.translateOnAxis(Am,e)}translateZ(e){return this.translateOnAxis(Cm,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(zi.copy(this.matrixWorld).invert())}lookAt(e,t,r){e.isVector3?_l.copy(e):_l.set(e,t,r);const a=this.parent;this.updateWorldMatrix(!0,!1),Xo.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?zi.lookAt(Xo,_l,this.up):zi.lookAt(_l,Xo,this.up),this.quaternion.setFromRotationMatrix(zi),a&&(zi.extractRotation(a.matrixWorld),Os.setFromRotationMatrix(zi),this.quaternion.premultiply(Os.invert()))}add(e){if(arguments.length>1){for(let t=0;t<arguments.length;t++)this.add(arguments[t]);return this}return e===this?(console.error("THREE.Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(Rm),zs.child=e,this.dispatchEvent(zs),zs.child=null):console.error("THREE.Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let r=0;r<arguments.length;r++)this.remove(arguments[r]);return this}const t=this.children.indexOf(e);return t!==-1&&(e.parent=null,this.children.splice(t,1),e.dispatchEvent(vy),Zu.child=e,this.dispatchEvent(Zu),Zu.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),zi.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),zi.multiply(e.parent.matrixWorld)),e.applyMatrix4(zi),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(Rm),zs.child=e,this.dispatchEvent(zs),zs.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,t){if(this[e]===t)return this;for(let r=0,a=this.children.length;r<a;r++){const u=this.children[r].getObjectByProperty(e,t);if(u!==void 0)return u}}getObjectsByProperty(e,t,r=[]){this[e]===t&&r.push(this);const a=this.children;for(let l=0,u=a.length;l<u;l++)a[l].getObjectsByProperty(e,t,r);return r}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Xo,e,my),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Xo,gy,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const t=this.matrixWorld.elements;return e.set(t[8],t[9],t[10]).normalize()}raycast(){}traverse(e){e(this);const t=this.children;for(let r=0,a=t.length;r<a;r++)t[r].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const t=this.children;for(let r=0,a=t.length;r<a;r++)t[r].traverseVisible(e)}traverseAncestors(e){const t=this.parent;t!==null&&(e(t),t.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale),this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const t=this.children;for(let r=0,a=t.length;r<a;r++)t[r].updateMatrixWorld(e)}updateWorldMatrix(e,t){const r=this.parent;if(e===!0&&r!==null&&r.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),t===!0){const a=this.children;for(let l=0,u=a.length;l<u;l++)a[l].updateWorldMatrix(!1,!0)}}toJSON(e){const t=e===void 0||typeof e=="string",r={};t&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},r.metadata={version:4.6,type:"Object",generator:"Object3D.toJSON"});const a={};a.uuid=this.uuid,a.type=this.type,this.name!==""&&(a.name=this.name),this.castShadow===!0&&(a.castShadow=!0),this.receiveShadow===!0&&(a.receiveShadow=!0),this.visible===!1&&(a.visible=!1),this.frustumCulled===!1&&(a.frustumCulled=!1),this.renderOrder!==0&&(a.renderOrder=this.renderOrder),Object.keys(this.userData).length>0&&(a.userData=this.userData),a.layers=this.layers.mask,a.matrix=this.matrix.toArray(),a.up=this.up.toArray(),this.matrixAutoUpdate===!1&&(a.matrixAutoUpdate=!1),this.isInstancedMesh&&(a.type="InstancedMesh",a.count=this.count,a.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(a.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(a.type="BatchedMesh",a.perObjectFrustumCulled=this.perObjectFrustumCulled,a.sortObjects=this.sortObjects,a.drawRanges=this._drawRanges,a.reservedRanges=this._reservedRanges,a.visibility=this._visibility,a.active=this._active,a.bounds=this._bounds.map(d=>({boxInitialized:d.boxInitialized,boxMin:d.box.min.toArray(),boxMax:d.box.max.toArray(),sphereInitialized:d.sphereInitialized,sphereRadius:d.sphere.radius,sphereCenter:d.sphere.center.toArray()})),a.maxInstanceCount=this._maxInstanceCount,a.maxVertexCount=this._maxVertexCount,a.maxIndexCount=this._maxIndexCount,a.geometryInitialized=this._geometryInitialized,a.geometryCount=this._geometryCount,a.matricesTexture=this._matricesTexture.toJSON(e),this._colorsTexture!==null&&(a.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(a.boundingSphere={center:a.boundingSphere.center.toArray(),radius:a.boundingSphere.radius}),this.boundingBox!==null&&(a.boundingBox={min:a.boundingBox.min.toArray(),max:a.boundingBox.max.toArray()}));function l(d,h){return d[h.uuid]===void 0&&(d[h.uuid]=h.toJSON(e)),h.uuid}if(this.isScene)this.background&&(this.background.isColor?a.background=this.background.toJSON():this.background.isTexture&&(a.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(a.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){a.geometry=l(e.geometries,this.geometry);const d=this.geometry.parameters;if(d!==void 0&&d.shapes!==void 0){const h=d.shapes;if(Array.isArray(h))for(let p=0,g=h.length;p<g;p++){const x=h[p];l(e.shapes,x)}else l(e.shapes,h)}}if(this.isSkinnedMesh&&(a.bindMode=this.bindMode,a.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(l(e.skeletons,this.skeleton),a.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const d=[];for(let h=0,p=this.material.length;h<p;h++)d.push(l(e.materials,this.material[h]));a.material=d}else a.material=l(e.materials,this.material);if(this.children.length>0){a.children=[];for(let d=0;d<this.children.length;d++)a.children.push(this.children[d].toJSON(e).object)}if(this.animations.length>0){a.animations=[];for(let d=0;d<this.animations.length;d++){const h=this.animations[d];a.animations.push(l(e.animations,h))}}if(t){const d=u(e.geometries),h=u(e.materials),p=u(e.textures),g=u(e.images),x=u(e.shapes),_=u(e.skeletons),S=u(e.animations),E=u(e.nodes);d.length>0&&(r.geometries=d),h.length>0&&(r.materials=h),p.length>0&&(r.textures=p),g.length>0&&(r.images=g),x.length>0&&(r.shapes=x),_.length>0&&(r.skeletons=_),S.length>0&&(r.animations=S),E.length>0&&(r.nodes=E)}return r.object=a,r;function u(d){const h=[];for(const p in d){const g=d[p];delete g.metadata,h.push(g)}return h}}clone(e){return new this.constructor().copy(this,e)}copy(e,t=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),t===!0)for(let r=0;r<e.children.length;r++){const a=e.children[r];this.add(a.clone())}return this}}un.DEFAULT_UP=new K(0,1,0);un.DEFAULT_MATRIX_AUTO_UPDATE=!0;un.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;const hi=new K,Bi=new K,Ju=new K,Hi=new K,Bs=new K,Hs=new K,Pm=new K,Qu=new K,ed=new K,td=new K,nd=new $t,id=new $t,rd=new $t;class ii{constructor(e=new K,t=new K,r=new K){this.a=e,this.b=t,this.c=r}static getNormal(e,t,r,a){a.subVectors(r,t),hi.subVectors(e,t),a.cross(hi);const l=a.lengthSq();return l>0?a.multiplyScalar(1/Math.sqrt(l)):a.set(0,0,0)}static getBarycoord(e,t,r,a,l){hi.subVectors(a,t),Bi.subVectors(r,t),Ju.subVectors(e,t);const u=hi.dot(hi),d=hi.dot(Bi),h=hi.dot(Ju),p=Bi.dot(Bi),g=Bi.dot(Ju),x=u*p-d*d;if(x===0)return l.set(0,0,0),null;const _=1/x,S=(p*h-d*g)*_,E=(u*g-d*h)*_;return l.set(1-S-E,E,S)}static containsPoint(e,t,r,a){return this.getBarycoord(e,t,r,a,Hi)===null?!1:Hi.x>=0&&Hi.y>=0&&Hi.x+Hi.y<=1}static getInterpolation(e,t,r,a,l,u,d,h){return this.getBarycoord(e,t,r,a,Hi)===null?(h.x=0,h.y=0,"z"in h&&(h.z=0),"w"in h&&(h.w=0),null):(h.setScalar(0),h.addScaledVector(l,Hi.x),h.addScaledVector(u,Hi.y),h.addScaledVector(d,Hi.z),h)}static getInterpolatedAttribute(e,t,r,a,l,u){return nd.setScalar(0),id.setScalar(0),rd.setScalar(0),nd.fromBufferAttribute(e,t),id.fromBufferAttribute(e,r),rd.fromBufferAttribute(e,a),u.setScalar(0),u.addScaledVector(nd,l.x),u.addScaledVector(id,l.y),u.addScaledVector(rd,l.z),u}static isFrontFacing(e,t,r,a){return hi.subVectors(r,t),Bi.subVectors(e,t),hi.cross(Bi).dot(a)<0}set(e,t,r){return this.a.copy(e),this.b.copy(t),this.c.copy(r),this}setFromPointsAndIndices(e,t,r,a){return this.a.copy(e[t]),this.b.copy(e[r]),this.c.copy(e[a]),this}setFromAttributeAndIndices(e,t,r,a){return this.a.fromBufferAttribute(e,t),this.b.fromBufferAttribute(e,r),this.c.fromBufferAttribute(e,a),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return hi.subVectors(this.c,this.b),Bi.subVectors(this.a,this.b),hi.cross(Bi).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return ii.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,t){return ii.getBarycoord(e,this.a,this.b,this.c,t)}getInterpolation(e,t,r,a,l){return ii.getInterpolation(e,this.a,this.b,this.c,t,r,a,l)}containsPoint(e){return ii.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return ii.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,t){const r=this.a,a=this.b,l=this.c;let u,d;Bs.subVectors(a,r),Hs.subVectors(l,r),Qu.subVectors(e,r);const h=Bs.dot(Qu),p=Hs.dot(Qu);if(h<=0&&p<=0)return t.copy(r);ed.subVectors(e,a);const g=Bs.dot(ed),x=Hs.dot(ed);if(g>=0&&x<=g)return t.copy(a);const _=h*x-g*p;if(_<=0&&h>=0&&g<=0)return u=h/(h-g),t.copy(r).addScaledVector(Bs,u);td.subVectors(e,l);const S=Bs.dot(td),E=Hs.dot(td);if(E>=0&&S<=E)return t.copy(l);const w=S*p-h*E;if(w<=0&&p>=0&&E<=0)return d=p/(p-E),t.copy(r).addScaledVector(Hs,d);const y=g*E-S*x;if(y<=0&&x-g>=0&&S-E>=0)return Pm.subVectors(l,a),d=(x-g)/(x-g+(S-E)),t.copy(a).addScaledVector(Pm,d);const v=1/(y+w+_);return u=w*v,d=_*v,t.copy(r).addScaledVector(Bs,u).addScaledVector(Hs,d)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}const K0={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},Er={h:0,s:0,l:0},yl={h:0,s:0,l:0};function sd(s,e,t){return t<0&&(t+=1),t>1&&(t-=1),t<1/6?s+(e-s)*6*t:t<1/2?e:t<2/3?s+(e-s)*6*(2/3-t):s}class yt{constructor(e,t,r){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,t,r)}set(e,t,r){if(t===void 0&&r===void 0){const a=e;a&&a.isColor?this.copy(a):typeof a=="number"?this.setHex(a):typeof a=="string"&&this.setStyle(a)}else this.setRGB(e,t,r);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,t=ei){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,Pt.toWorkingColorSpace(this,t),this}setRGB(e,t,r,a=Pt.workingColorSpace){return this.r=e,this.g=t,this.b=r,Pt.toWorkingColorSpace(this,a),this}setHSL(e,t,r,a=Pt.workingColorSpace){if(e=Sf(e,1),t=vt(t,0,1),r=vt(r,0,1),t===0)this.r=this.g=this.b=r;else{const l=r<=.5?r*(1+t):r+t-r*t,u=2*r-l;this.r=sd(u,l,e+1/3),this.g=sd(u,l,e),this.b=sd(u,l,e-1/3)}return Pt.toWorkingColorSpace(this,a),this}setStyle(e,t=ei){function r(l){l!==void 0&&parseFloat(l)<1&&console.warn("THREE.Color: Alpha component of "+e+" will be ignored.")}let a;if(a=/^(\w+)\(([^\)]*)\)/.exec(e)){let l;const u=a[1],d=a[2];switch(u){case"rgb":case"rgba":if(l=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(d))return r(l[4]),this.setRGB(Math.min(255,parseInt(l[1],10))/255,Math.min(255,parseInt(l[2],10))/255,Math.min(255,parseInt(l[3],10))/255,t);if(l=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(d))return r(l[4]),this.setRGB(Math.min(100,parseInt(l[1],10))/100,Math.min(100,parseInt(l[2],10))/100,Math.min(100,parseInt(l[3],10))/100,t);break;case"hsl":case"hsla":if(l=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(d))return r(l[4]),this.setHSL(parseFloat(l[1])/360,parseFloat(l[2])/100,parseFloat(l[3])/100,t);break;default:console.warn("THREE.Color: Unknown color model "+e)}}else if(a=/^\#([A-Fa-f\d]+)$/.exec(e)){const l=a[1],u=l.length;if(u===3)return this.setRGB(parseInt(l.charAt(0),16)/15,parseInt(l.charAt(1),16)/15,parseInt(l.charAt(2),16)/15,t);if(u===6)return this.setHex(parseInt(l,16),t);console.warn("THREE.Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,t);return this}setColorName(e,t=ei){const r=K0[e.toLowerCase()];return r!==void 0?this.setHex(r,t):console.warn("THREE.Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=$i(e.r),this.g=$i(e.g),this.b=$i(e.b),this}copyLinearToSRGB(e){return this.r=Qs(e.r),this.g=Qs(e.g),this.b=Qs(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=ei){return Pt.fromWorkingColorSpace(Sn.copy(this),e),Math.round(vt(Sn.r*255,0,255))*65536+Math.round(vt(Sn.g*255,0,255))*256+Math.round(vt(Sn.b*255,0,255))}getHexString(e=ei){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,t=Pt.workingColorSpace){Pt.fromWorkingColorSpace(Sn.copy(this),t);const r=Sn.r,a=Sn.g,l=Sn.b,u=Math.max(r,a,l),d=Math.min(r,a,l);let h,p;const g=(d+u)/2;if(d===u)h=0,p=0;else{const x=u-d;switch(p=g<=.5?x/(u+d):x/(2-u-d),u){case r:h=(a-l)/x+(a<l?6:0);break;case a:h=(l-r)/x+2;break;case l:h=(r-a)/x+4;break}h/=6}return e.h=h,e.s=p,e.l=g,e}getRGB(e,t=Pt.workingColorSpace){return Pt.fromWorkingColorSpace(Sn.copy(this),t),e.r=Sn.r,e.g=Sn.g,e.b=Sn.b,e}getStyle(e=ei){Pt.fromWorkingColorSpace(Sn.copy(this),e);const t=Sn.r,r=Sn.g,a=Sn.b;return e!==ei?`color(${e} ${t.toFixed(3)} ${r.toFixed(3)} ${a.toFixed(3)})`:`rgb(${Math.round(t*255)},${Math.round(r*255)},${Math.round(a*255)})`}offsetHSL(e,t,r){return this.getHSL(Er),this.setHSL(Er.h+e,Er.s+t,Er.l+r)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,t){return this.r=e.r+t.r,this.g=e.g+t.g,this.b=e.b+t.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,t){return this.r+=(e.r-this.r)*t,this.g+=(e.g-this.g)*t,this.b+=(e.b-this.b)*t,this}lerpColors(e,t,r){return this.r=e.r+(t.r-e.r)*r,this.g=e.g+(t.g-e.g)*r,this.b=e.b+(t.b-e.b)*r,this}lerpHSL(e,t){this.getHSL(Er),e.getHSL(yl);const r=Zo(Er.h,yl.h,t),a=Zo(Er.s,yl.s,t),l=Zo(Er.l,yl.l,t);return this.setHSL(r,a,l),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const t=this.r,r=this.g,a=this.b,l=e.elements;return this.r=l[0]*t+l[3]*r+l[6]*a,this.g=l[1]*t+l[4]*r+l[7]*a,this.b=l[2]*t+l[5]*r+l[8]*a,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,t=0){return this.r=e[t],this.g=e[t+1],this.b=e[t+2],this}toArray(e=[],t=0){return e[t]=this.r,e[t+1]=this.g,e[t+2]=this.b,e}fromBufferAttribute(e,t){return this.r=e.getX(t),this.g=e.getY(t),this.b=e.getZ(t),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const Sn=new yt;yt.NAMES=K0;let xy=0;class co extends ao{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:xy++}),this.uuid=lo(),this.name="",this.type="Material",this.blending=Ks,this.side=Rr,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=wd,this.blendDst=Td,this.blendEquation=ns,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new yt(0,0,0),this.blendAlpha=0,this.depthFunc=eo,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=mm,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Ls,this.stencilZFail=Ls,this.stencilZPass=Ls,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const t in e){const r=e[t];if(r===void 0){console.warn(`THREE.Material: parameter '${t}' has value of undefined.`);continue}const a=this[t];if(a===void 0){console.warn(`THREE.Material: '${t}' is not a property of THREE.${this.type}.`);continue}a&&a.isColor?a.set(r):a&&a.isVector3&&r&&r.isVector3?a.copy(r):this[t]=r}}toJSON(e){const t=e===void 0||typeof e=="string";t&&(e={textures:{},images:{}});const r={metadata:{version:4.6,type:"Material",generator:"Material.toJSON"}};r.uuid=this.uuid,r.type=this.type,this.name!==""&&(r.name=this.name),this.color&&this.color.isColor&&(r.color=this.color.getHex()),this.roughness!==void 0&&(r.roughness=this.roughness),this.metalness!==void 0&&(r.metalness=this.metalness),this.sheen!==void 0&&(r.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(r.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(r.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(r.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(r.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(r.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(r.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(r.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(r.shininess=this.shininess),this.clearcoat!==void 0&&(r.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(r.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(r.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(r.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(r.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,r.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.dispersion!==void 0&&(r.dispersion=this.dispersion),this.iridescence!==void 0&&(r.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(r.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(r.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(r.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(r.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(r.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(r.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(r.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(r.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(r.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(r.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(r.lightMap=this.lightMap.toJSON(e).uuid,r.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(r.aoMap=this.aoMap.toJSON(e).uuid,r.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(r.bumpMap=this.bumpMap.toJSON(e).uuid,r.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(r.normalMap=this.normalMap.toJSON(e).uuid,r.normalMapType=this.normalMapType,r.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(r.displacementMap=this.displacementMap.toJSON(e).uuid,r.displacementScale=this.displacementScale,r.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(r.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(r.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(r.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(r.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(r.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(r.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(r.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(r.combine=this.combine)),this.envMapRotation!==void 0&&(r.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(r.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(r.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(r.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(r.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(r.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(r.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(r.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(r.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(r.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(r.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(r.size=this.size),this.shadowSide!==null&&(r.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(r.sizeAttenuation=this.sizeAttenuation),this.blending!==Ks&&(r.blending=this.blending),this.side!==Rr&&(r.side=this.side),this.vertexColors===!0&&(r.vertexColors=!0),this.opacity<1&&(r.opacity=this.opacity),this.transparent===!0&&(r.transparent=!0),this.blendSrc!==wd&&(r.blendSrc=this.blendSrc),this.blendDst!==Td&&(r.blendDst=this.blendDst),this.blendEquation!==ns&&(r.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(r.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(r.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(r.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(r.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(r.blendAlpha=this.blendAlpha),this.depthFunc!==eo&&(r.depthFunc=this.depthFunc),this.depthTest===!1&&(r.depthTest=this.depthTest),this.depthWrite===!1&&(r.depthWrite=this.depthWrite),this.colorWrite===!1&&(r.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(r.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==mm&&(r.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(r.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(r.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Ls&&(r.stencilFail=this.stencilFail),this.stencilZFail!==Ls&&(r.stencilZFail=this.stencilZFail),this.stencilZPass!==Ls&&(r.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(r.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(r.rotation=this.rotation),this.polygonOffset===!0&&(r.polygonOffset=!0),this.polygonOffsetFactor!==0&&(r.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(r.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(r.linewidth=this.linewidth),this.dashSize!==void 0&&(r.dashSize=this.dashSize),this.gapSize!==void 0&&(r.gapSize=this.gapSize),this.scale!==void 0&&(r.scale=this.scale),this.dithering===!0&&(r.dithering=!0),this.alphaTest>0&&(r.alphaTest=this.alphaTest),this.alphaHash===!0&&(r.alphaHash=!0),this.alphaToCoverage===!0&&(r.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(r.premultipliedAlpha=!0),this.forceSinglePass===!0&&(r.forceSinglePass=!0),this.wireframe===!0&&(r.wireframe=!0),this.wireframeLinewidth>1&&(r.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(r.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(r.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(r.flatShading=!0),this.visible===!1&&(r.visible=!1),this.toneMapped===!1&&(r.toneMapped=!1),this.fog===!1&&(r.fog=!1),Object.keys(this.userData).length>0&&(r.userData=this.userData);function a(l){const u=[];for(const d in l){const h=l[d];delete h.metadata,u.push(h)}return u}if(t){const l=a(e.textures),u=a(e.images);l.length>0&&(r.textures=l),u.length>0&&(r.images=u)}return r}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const t=e.clippingPlanes;let r=null;if(t!==null){const a=t.length;r=new Array(a);for(let l=0;l!==a;++l)r[l]=t[l].clone()}return this.clippingPlanes=r,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}onBuild(){console.warn("Material: onBuild() has been removed.")}}class En extends co{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new yt(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new Ti,this.combine=N0,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const Jt=new K,Sl=new Ke;class wi{constructor(e,t,r=!1){if(Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,this.name="",this.array=e,this.itemSize=t,this.count=e!==void 0?e.length/t:0,this.normalized=r,this.usage=gm,this.updateRanges=[],this.gpuType=Wi,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,t){this.updateRanges.push({start:e,count:t})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,t,r){e*=this.itemSize,r*=t.itemSize;for(let a=0,l=this.itemSize;a<l;a++)this.array[e+a]=t.array[r+a];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let t=0,r=this.count;t<r;t++)Sl.fromBufferAttribute(this,t),Sl.applyMatrix3(e),this.setXY(t,Sl.x,Sl.y);else if(this.itemSize===3)for(let t=0,r=this.count;t<r;t++)Jt.fromBufferAttribute(this,t),Jt.applyMatrix3(e),this.setXYZ(t,Jt.x,Jt.y,Jt.z);return this}applyMatrix4(e){for(let t=0,r=this.count;t<r;t++)Jt.fromBufferAttribute(this,t),Jt.applyMatrix4(e),this.setXYZ(t,Jt.x,Jt.y,Jt.z);return this}applyNormalMatrix(e){for(let t=0,r=this.count;t<r;t++)Jt.fromBufferAttribute(this,t),Jt.applyNormalMatrix(e),this.setXYZ(t,Jt.x,Jt.y,Jt.z);return this}transformDirection(e){for(let t=0,r=this.count;t<r;t++)Jt.fromBufferAttribute(this,t),Jt.transformDirection(e),this.setXYZ(t,Jt.x,Jt.y,Jt.z);return this}set(e,t=0){return this.array.set(e,t),this}getComponent(e,t){let r=this.array[e*this.itemSize+t];return this.normalized&&(r=Xs(r,this.array)),r}setComponent(e,t,r){return this.normalized&&(r=Rn(r,this.array)),this.array[e*this.itemSize+t]=r,this}getX(e){let t=this.array[e*this.itemSize];return this.normalized&&(t=Xs(t,this.array)),t}setX(e,t){return this.normalized&&(t=Rn(t,this.array)),this.array[e*this.itemSize]=t,this}getY(e){let t=this.array[e*this.itemSize+1];return this.normalized&&(t=Xs(t,this.array)),t}setY(e,t){return this.normalized&&(t=Rn(t,this.array)),this.array[e*this.itemSize+1]=t,this}getZ(e){let t=this.array[e*this.itemSize+2];return this.normalized&&(t=Xs(t,this.array)),t}setZ(e,t){return this.normalized&&(t=Rn(t,this.array)),this.array[e*this.itemSize+2]=t,this}getW(e){let t=this.array[e*this.itemSize+3];return this.normalized&&(t=Xs(t,this.array)),t}setW(e,t){return this.normalized&&(t=Rn(t,this.array)),this.array[e*this.itemSize+3]=t,this}setXY(e,t,r){return e*=this.itemSize,this.normalized&&(t=Rn(t,this.array),r=Rn(r,this.array)),this.array[e+0]=t,this.array[e+1]=r,this}setXYZ(e,t,r,a){return e*=this.itemSize,this.normalized&&(t=Rn(t,this.array),r=Rn(r,this.array),a=Rn(a,this.array)),this.array[e+0]=t,this.array[e+1]=r,this.array[e+2]=a,this}setXYZW(e,t,r,a,l){return e*=this.itemSize,this.normalized&&(t=Rn(t,this.array),r=Rn(r,this.array),a=Rn(a,this.array),l=Rn(l,this.array)),this.array[e+0]=t,this.array[e+1]=r,this.array[e+2]=a,this.array[e+3]=l,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==gm&&(e.usage=this.usage),e}}class Z0 extends wi{constructor(e,t,r){super(new Uint16Array(e),t,r)}}class J0 extends wi{constructor(e,t,r){super(new Uint32Array(e),t,r)}}class Ft extends wi{constructor(e,t,r){super(new Float32Array(e),t,r)}}let _y=0;const Qn=new Vt,od=new un,Vs=new K,Wn=new ra,Yo=new ra,cn=new K;class Yt extends ao{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:_y++}),this.uuid=lo(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(W0(e)?J0:Z0)(e,1):this.index=e,this}setIndirect(e){return this.indirect=e,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,t){return this.attributes[e]=t,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,t,r=0){this.groups.push({start:e,count:t,materialIndex:r})}clearGroups(){this.groups=[]}setDrawRange(e,t){this.drawRange.start=e,this.drawRange.count=t}applyMatrix4(e){const t=this.attributes.position;t!==void 0&&(t.applyMatrix4(e),t.needsUpdate=!0);const r=this.attributes.normal;if(r!==void 0){const l=new ht().getNormalMatrix(e);r.applyNormalMatrix(l),r.needsUpdate=!0}const a=this.attributes.tangent;return a!==void 0&&(a.transformDirection(e),a.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(e){return Qn.makeRotationFromQuaternion(e),this.applyMatrix4(Qn),this}rotateX(e){return Qn.makeRotationX(e),this.applyMatrix4(Qn),this}rotateY(e){return Qn.makeRotationY(e),this.applyMatrix4(Qn),this}rotateZ(e){return Qn.makeRotationZ(e),this.applyMatrix4(Qn),this}translate(e,t,r){return Qn.makeTranslation(e,t,r),this.applyMatrix4(Qn),this}scale(e,t,r){return Qn.makeScale(e,t,r),this.applyMatrix4(Qn),this}lookAt(e){return od.lookAt(e),od.updateMatrix(),this.applyMatrix4(od.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(Vs).negate(),this.translate(Vs.x,Vs.y,Vs.z),this}setFromPoints(e){const t=this.getAttribute("position");if(t===void 0){const r=[];for(let a=0,l=e.length;a<l;a++){const u=e[a];r.push(u.x,u.y,u.z||0)}this.setAttribute("position",new Ft(r,3))}else{const r=Math.min(e.length,t.count);for(let a=0;a<r;a++){const l=e[a];t.setXYZ(a,l.x,l.y,l.z||0)}e.length>t.count&&console.warn("THREE.BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),t.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new ra);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new K(-1/0,-1/0,-1/0),new K(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),t)for(let r=0,a=t.length;r<a;r++){const l=t[r];Wn.setFromBufferAttribute(l),this.morphTargetsRelative?(cn.addVectors(this.boundingBox.min,Wn.min),this.boundingBox.expandByPoint(cn),cn.addVectors(this.boundingBox.max,Wn.max),this.boundingBox.expandByPoint(cn)):(this.boundingBox.expandByPoint(Wn.min),this.boundingBox.expandByPoint(Wn.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&console.error('THREE.BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new ic);const e=this.attributes.position,t=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){console.error("THREE.BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new K,1/0);return}if(e){const r=this.boundingSphere.center;if(Wn.setFromBufferAttribute(e),t)for(let l=0,u=t.length;l<u;l++){const d=t[l];Yo.setFromBufferAttribute(d),this.morphTargetsRelative?(cn.addVectors(Wn.min,Yo.min),Wn.expandByPoint(cn),cn.addVectors(Wn.max,Yo.max),Wn.expandByPoint(cn)):(Wn.expandByPoint(Yo.min),Wn.expandByPoint(Yo.max))}Wn.getCenter(r);let a=0;for(let l=0,u=e.count;l<u;l++)cn.fromBufferAttribute(e,l),a=Math.max(a,r.distanceToSquared(cn));if(t)for(let l=0,u=t.length;l<u;l++){const d=t[l],h=this.morphTargetsRelative;for(let p=0,g=d.count;p<g;p++)cn.fromBufferAttribute(d,p),h&&(Vs.fromBufferAttribute(e,p),cn.add(Vs)),a=Math.max(a,r.distanceToSquared(cn))}this.boundingSphere.radius=Math.sqrt(a),isNaN(this.boundingSphere.radius)&&console.error('THREE.BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,t=this.attributes;if(e===null||t.position===void 0||t.normal===void 0||t.uv===void 0){console.error("THREE.BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const r=t.position,a=t.normal,l=t.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new wi(new Float32Array(4*r.count),4));const u=this.getAttribute("tangent"),d=[],h=[];for(let j=0;j<r.count;j++)d[j]=new K,h[j]=new K;const p=new K,g=new K,x=new K,_=new Ke,S=new Ke,E=new Ke,w=new K,y=new K;function v(j,N,A){p.fromBufferAttribute(r,j),g.fromBufferAttribute(r,N),x.fromBufferAttribute(r,A),_.fromBufferAttribute(l,j),S.fromBufferAttribute(l,N),E.fromBufferAttribute(l,A),g.sub(p),x.sub(p),S.sub(_),E.sub(_);const V=1/(S.x*E.y-E.x*S.y);isFinite(V)&&(w.copy(g).multiplyScalar(E.y).addScaledVector(x,-S.y).multiplyScalar(V),y.copy(x).multiplyScalar(S.x).addScaledVector(g,-E.x).multiplyScalar(V),d[j].add(w),d[N].add(w),d[A].add(w),h[j].add(y),h[N].add(y),h[A].add(y))}let P=this.groups;P.length===0&&(P=[{start:0,count:e.count}]);for(let j=0,N=P.length;j<N;++j){const A=P[j],V=A.start,B=A.count;for(let Y=V,ee=V+B;Y<ee;Y+=3)v(e.getX(Y+0),e.getX(Y+1),e.getX(Y+2))}const D=new K,R=new K,F=new K,I=new K;function k(j){F.fromBufferAttribute(a,j),I.copy(F);const N=d[j];D.copy(N),D.sub(F.multiplyScalar(F.dot(N))).normalize(),R.crossVectors(I,N);const V=R.dot(h[j])<0?-1:1;u.setXYZW(j,D.x,D.y,D.z,V)}for(let j=0,N=P.length;j<N;++j){const A=P[j],V=A.start,B=A.count;for(let Y=V,ee=V+B;Y<ee;Y+=3)k(e.getX(Y+0)),k(e.getX(Y+1)),k(e.getX(Y+2))}}computeVertexNormals(){const e=this.index,t=this.getAttribute("position");if(t!==void 0){let r=this.getAttribute("normal");if(r===void 0)r=new wi(new Float32Array(t.count*3),3),this.setAttribute("normal",r);else for(let _=0,S=r.count;_<S;_++)r.setXYZ(_,0,0,0);const a=new K,l=new K,u=new K,d=new K,h=new K,p=new K,g=new K,x=new K;if(e)for(let _=0,S=e.count;_<S;_+=3){const E=e.getX(_+0),w=e.getX(_+1),y=e.getX(_+2);a.fromBufferAttribute(t,E),l.fromBufferAttribute(t,w),u.fromBufferAttribute(t,y),g.subVectors(u,l),x.subVectors(a,l),g.cross(x),d.fromBufferAttribute(r,E),h.fromBufferAttribute(r,w),p.fromBufferAttribute(r,y),d.add(g),h.add(g),p.add(g),r.setXYZ(E,d.x,d.y,d.z),r.setXYZ(w,h.x,h.y,h.z),r.setXYZ(y,p.x,p.y,p.z)}else for(let _=0,S=t.count;_<S;_+=3)a.fromBufferAttribute(t,_+0),l.fromBufferAttribute(t,_+1),u.fromBufferAttribute(t,_+2),g.subVectors(u,l),x.subVectors(a,l),g.cross(x),r.setXYZ(_+0,g.x,g.y,g.z),r.setXYZ(_+1,g.x,g.y,g.z),r.setXYZ(_+2,g.x,g.y,g.z);this.normalizeNormals(),r.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let t=0,r=e.count;t<r;t++)cn.fromBufferAttribute(e,t),cn.normalize(),e.setXYZ(t,cn.x,cn.y,cn.z)}toNonIndexed(){function e(d,h){const p=d.array,g=d.itemSize,x=d.normalized,_=new p.constructor(h.length*g);let S=0,E=0;for(let w=0,y=h.length;w<y;w++){d.isInterleavedBufferAttribute?S=h[w]*d.data.stride+d.offset:S=h[w]*g;for(let v=0;v<g;v++)_[E++]=p[S++]}return new wi(_,g,x)}if(this.index===null)return console.warn("THREE.BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const t=new Yt,r=this.index.array,a=this.attributes;for(const d in a){const h=a[d],p=e(h,r);t.setAttribute(d,p)}const l=this.morphAttributes;for(const d in l){const h=[],p=l[d];for(let g=0,x=p.length;g<x;g++){const _=p[g],S=e(_,r);h.push(S)}t.morphAttributes[d]=h}t.morphTargetsRelative=this.morphTargetsRelative;const u=this.groups;for(let d=0,h=u.length;d<h;d++){const p=u[d];t.addGroup(p.start,p.count,p.materialIndex)}return t}toJSON(){const e={metadata:{version:4.6,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0){const h=this.parameters;for(const p in h)h[p]!==void 0&&(e[p]=h[p]);return e}e.data={attributes:{}};const t=this.index;t!==null&&(e.data.index={type:t.array.constructor.name,array:Array.prototype.slice.call(t.array)});const r=this.attributes;for(const h in r){const p=r[h];e.data.attributes[h]=p.toJSON(e.data)}const a={};let l=!1;for(const h in this.morphAttributes){const p=this.morphAttributes[h],g=[];for(let x=0,_=p.length;x<_;x++){const S=p[x];g.push(S.toJSON(e.data))}g.length>0&&(a[h]=g,l=!0)}l&&(e.data.morphAttributes=a,e.data.morphTargetsRelative=this.morphTargetsRelative);const u=this.groups;u.length>0&&(e.data.groups=JSON.parse(JSON.stringify(u)));const d=this.boundingSphere;return d!==null&&(e.data.boundingSphere={center:d.center.toArray(),radius:d.radius}),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const t={};this.name=e.name;const r=e.index;r!==null&&this.setIndex(r.clone(t));const a=e.attributes;for(const p in a){const g=a[p];this.setAttribute(p,g.clone(t))}const l=e.morphAttributes;for(const p in l){const g=[],x=l[p];for(let _=0,S=x.length;_<S;_++)g.push(x[_].clone(t));this.morphAttributes[p]=g}this.morphTargetsRelative=e.morphTargetsRelative;const u=e.groups;for(let p=0,g=u.length;p<g;p++){const x=u[p];this.addGroup(x.start,x.count,x.materialIndex)}const d=e.boundingBox;d!==null&&(this.boundingBox=d.clone());const h=e.boundingSphere;return h!==null&&(this.boundingSphere=h.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}}const Nm=new Vt,Kr=new $0,Ml=new ic,Lm=new K,El=new K,wl=new K,Tl=new K,ad=new K,bl=new K,Dm=new K,Al=new K;class Tt extends un{constructor(e=new Yt,t=new En){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const t=this.geometry.morphAttributes,r=Object.keys(t);if(r.length>0){const a=t[r[0]];if(a!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let l=0,u=a.length;l<u;l++){const d=a[l].name||String(l);this.morphTargetInfluences.push(0),this.morphTargetDictionary[d]=l}}}}getVertexPosition(e,t){const r=this.geometry,a=r.attributes.position,l=r.morphAttributes.position,u=r.morphTargetsRelative;t.fromBufferAttribute(a,e);const d=this.morphTargetInfluences;if(l&&d){bl.set(0,0,0);for(let h=0,p=l.length;h<p;h++){const g=d[h],x=l[h];g!==0&&(ad.fromBufferAttribute(x,e),u?bl.addScaledVector(ad,g):bl.addScaledVector(ad.sub(t),g))}t.add(bl)}return t}raycast(e,t){const r=this.geometry,a=this.material,l=this.matrixWorld;a!==void 0&&(r.boundingSphere===null&&r.computeBoundingSphere(),Ml.copy(r.boundingSphere),Ml.applyMatrix4(l),Kr.copy(e.ray).recast(e.near),!(Ml.containsPoint(Kr.origin)===!1&&(Kr.intersectSphere(Ml,Lm)===null||Kr.origin.distanceToSquared(Lm)>(e.far-e.near)**2))&&(Nm.copy(l).invert(),Kr.copy(e.ray).applyMatrix4(Nm),!(r.boundingBox!==null&&Kr.intersectsBox(r.boundingBox)===!1)&&this._computeIntersections(e,t,Kr)))}_computeIntersections(e,t,r){let a;const l=this.geometry,u=this.material,d=l.index,h=l.attributes.position,p=l.attributes.uv,g=l.attributes.uv1,x=l.attributes.normal,_=l.groups,S=l.drawRange;if(d!==null)if(Array.isArray(u))for(let E=0,w=_.length;E<w;E++){const y=_[E],v=u[y.materialIndex],P=Math.max(y.start,S.start),D=Math.min(d.count,Math.min(y.start+y.count,S.start+S.count));for(let R=P,F=D;R<F;R+=3){const I=d.getX(R),k=d.getX(R+1),j=d.getX(R+2);a=Cl(this,v,e,r,p,g,x,I,k,j),a&&(a.faceIndex=Math.floor(R/3),a.face.materialIndex=y.materialIndex,t.push(a))}}else{const E=Math.max(0,S.start),w=Math.min(d.count,S.start+S.count);for(let y=E,v=w;y<v;y+=3){const P=d.getX(y),D=d.getX(y+1),R=d.getX(y+2);a=Cl(this,u,e,r,p,g,x,P,D,R),a&&(a.faceIndex=Math.floor(y/3),t.push(a))}}else if(h!==void 0)if(Array.isArray(u))for(let E=0,w=_.length;E<w;E++){const y=_[E],v=u[y.materialIndex],P=Math.max(y.start,S.start),D=Math.min(h.count,Math.min(y.start+y.count,S.start+S.count));for(let R=P,F=D;R<F;R+=3){const I=R,k=R+1,j=R+2;a=Cl(this,v,e,r,p,g,x,I,k,j),a&&(a.faceIndex=Math.floor(R/3),a.face.materialIndex=y.materialIndex,t.push(a))}}else{const E=Math.max(0,S.start),w=Math.min(h.count,S.start+S.count);for(let y=E,v=w;y<v;y+=3){const P=y,D=y+1,R=y+2;a=Cl(this,u,e,r,p,g,x,P,D,R),a&&(a.faceIndex=Math.floor(y/3),t.push(a))}}}}function yy(s,e,t,r,a,l,u,d){let h;if(e.side===On?h=r.intersectTriangle(u,l,a,!0,d):h=r.intersectTriangle(a,l,u,e.side===Rr,d),h===null)return null;Al.copy(d),Al.applyMatrix4(s.matrixWorld);const p=t.ray.origin.distanceTo(Al);return p<t.near||p>t.far?null:{distance:p,point:Al.clone(),object:s}}function Cl(s,e,t,r,a,l,u,d,h,p){s.getVertexPosition(d,El),s.getVertexPosition(h,wl),s.getVertexPosition(p,Tl);const g=yy(s,e,t,r,El,wl,Tl,Dm);if(g){const x=new K;ii.getBarycoord(Dm,El,wl,Tl,x),a&&(g.uv=ii.getInterpolatedAttribute(a,d,h,p,x,new Ke)),l&&(g.uv1=ii.getInterpolatedAttribute(l,d,h,p,x,new Ke)),u&&(g.normal=ii.getInterpolatedAttribute(u,d,h,p,x,new K),g.normal.dot(r.direction)>0&&g.normal.multiplyScalar(-1));const _={a:d,b:h,c:p,normal:new K,materialIndex:0};ii.getNormal(El,wl,Tl,_.normal),g.face=_,g.barycoord=x}return g}class mi extends Yt{constructor(e=1,t=1,r=1,a=1,l=1,u=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:t,depth:r,widthSegments:a,heightSegments:l,depthSegments:u};const d=this;a=Math.floor(a),l=Math.floor(l),u=Math.floor(u);const h=[],p=[],g=[],x=[];let _=0,S=0;E("z","y","x",-1,-1,r,t,e,u,l,0),E("z","y","x",1,-1,r,t,-e,u,l,1),E("x","z","y",1,1,e,r,t,a,u,2),E("x","z","y",1,-1,e,r,-t,a,u,3),E("x","y","z",1,-1,e,t,r,a,l,4),E("x","y","z",-1,-1,e,t,-r,a,l,5),this.setIndex(h),this.setAttribute("position",new Ft(p,3)),this.setAttribute("normal",new Ft(g,3)),this.setAttribute("uv",new Ft(x,2));function E(w,y,v,P,D,R,F,I,k,j,N){const A=R/k,V=F/j,B=R/2,Y=F/2,ee=I/2,ce=k+1,W=j+1;let J=0,O=0;const ae=new K;for(let se=0;se<W;se++){const z=se*V-Y;for(let oe=0;oe<ce;oe++){const Ne=oe*A-B;ae[w]=Ne*P,ae[y]=z*D,ae[v]=ee,p.push(ae.x,ae.y,ae.z),ae[w]=0,ae[y]=0,ae[v]=I>0?1:-1,g.push(ae.x,ae.y,ae.z),x.push(oe/k),x.push(1-se/j),J+=1}}for(let se=0;se<j;se++)for(let z=0;z<k;z++){const oe=_+z+ce*se,Ne=_+z+ce*(se+1),ne=_+(z+1)+ce*(se+1),fe=_+(z+1)+ce*se;h.push(oe,Ne,fe),h.push(Ne,ne,fe),O+=6}d.addGroup(S,O,N),S+=O,_+=J}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new mi(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}function oo(s){const e={};for(const t in s){e[t]={};for(const r in s[t]){const a=s[t][r];a&&(a.isColor||a.isMatrix3||a.isMatrix4||a.isVector2||a.isVector3||a.isVector4||a.isTexture||a.isQuaternion)?a.isRenderTargetTexture?(console.warn("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[t][r]=null):e[t][r]=a.clone():Array.isArray(a)?e[t][r]=a.slice():e[t][r]=a}}return e}function Pn(s){const e={};for(let t=0;t<s.length;t++){const r=oo(s[t]);for(const a in r)e[a]=r[a]}return e}function Sy(s){const e=[];for(let t=0;t<s.length;t++)e.push(s[t].clone());return e}function Q0(s){const e=s.getRenderTarget();return e===null?s.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:Pt.workingColorSpace}const My={clone:oo,merge:Pn};var Ey=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,wy=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class Pr extends co{constructor(e){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=Ey,this.fragmentShader=wy,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=oo(e.uniforms),this.uniformsGroups=Sy(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this}toJSON(e){const t=super.toJSON(e);t.glslVersion=this.glslVersion,t.uniforms={};for(const a in this.uniforms){const u=this.uniforms[a].value;u&&u.isTexture?t.uniforms[a]={type:"t",value:u.toJSON(e).uuid}:u&&u.isColor?t.uniforms[a]={type:"c",value:u.getHex()}:u&&u.isVector2?t.uniforms[a]={type:"v2",value:u.toArray()}:u&&u.isVector3?t.uniforms[a]={type:"v3",value:u.toArray()}:u&&u.isVector4?t.uniforms[a]={type:"v4",value:u.toArray()}:u&&u.isMatrix3?t.uniforms[a]={type:"m3",value:u.toArray()}:u&&u.isMatrix4?t.uniforms[a]={type:"m4",value:u.toArray()}:t.uniforms[a]={value:u}}Object.keys(this.defines).length>0&&(t.defines=this.defines),t.vertexShader=this.vertexShader,t.fragmentShader=this.fragmentShader,t.lights=this.lights,t.clipping=this.clipping;const r={};for(const a in this.extensions)this.extensions[a]===!0&&(r[a]=!0);return Object.keys(r).length>0&&(t.extensions=r),t}}class eg extends un{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new Vt,this.projectionMatrix=new Vt,this.projectionMatrixInverse=new Vt,this.coordinateSystem=Xi}copy(e,t){return super.copy(e,t),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorldInverse.copy(this.matrixWorld).invert()}updateWorldMatrix(e,t){super.updateWorldMatrix(e,t),this.matrixWorldInverse.copy(this.matrixWorld).invert()}clone(){return new this.constructor().copy(this)}}const wr=new K,Im=new Ke,Um=new Ke;class ti extends eg{constructor(e=50,t=1,r=.1,a=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=r,this.far=a,this.focus=10,this.aspect=t,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const t=.5*this.getFilmHeight()/e;this.fov=ta*2*Math.atan(t),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(Js*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return ta*2*Math.atan(Math.tan(Js*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,t,r){wr.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),t.set(wr.x,wr.y).multiplyScalar(-e/wr.z),wr.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),r.set(wr.x,wr.y).multiplyScalar(-e/wr.z)}getViewSize(e,t){return this.getViewBounds(e,Im,Um),t.subVectors(Um,Im)}setViewOffset(e,t,r,a,l,u){this.aspect=e/t,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=r,this.view.offsetY=a,this.view.width=l,this.view.height=u,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let t=e*Math.tan(Js*.5*this.fov)/this.zoom,r=2*t,a=this.aspect*r,l=-.5*a;const u=this.view;if(this.view!==null&&this.view.enabled){const h=u.fullWidth,p=u.fullHeight;l+=u.offsetX*a/h,t-=u.offsetY*r/p,a*=u.width/h,r*=u.height/p}const d=this.filmOffset;d!==0&&(l+=e*d/this.getFilmWidth()),this.projectionMatrix.makePerspective(l,l+a,t,t-r,e,this.far,this.coordinateSystem),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.fov=this.fov,t.object.zoom=this.zoom,t.object.near=this.near,t.object.far=this.far,t.object.focus=this.focus,t.object.aspect=this.aspect,this.view!==null&&(t.object.view=Object.assign({},this.view)),t.object.filmGauge=this.filmGauge,t.object.filmOffset=this.filmOffset,t}}const Gs=-90,js=1;class Ty extends un{constructor(e,t,r){super(),this.type="CubeCamera",this.renderTarget=r,this.coordinateSystem=null,this.activeMipmapLevel=0;const a=new ti(Gs,js,e,t);a.layers=this.layers,this.add(a);const l=new ti(Gs,js,e,t);l.layers=this.layers,this.add(l);const u=new ti(Gs,js,e,t);u.layers=this.layers,this.add(u);const d=new ti(Gs,js,e,t);d.layers=this.layers,this.add(d);const h=new ti(Gs,js,e,t);h.layers=this.layers,this.add(h);const p=new ti(Gs,js,e,t);p.layers=this.layers,this.add(p)}updateCoordinateSystem(){const e=this.coordinateSystem,t=this.children.concat(),[r,a,l,u,d,h]=t;for(const p of t)this.remove(p);if(e===Xi)r.up.set(0,1,0),r.lookAt(1,0,0),a.up.set(0,1,0),a.lookAt(-1,0,0),l.up.set(0,0,-1),l.lookAt(0,1,0),u.up.set(0,0,1),u.lookAt(0,-1,0),d.up.set(0,1,0),d.lookAt(0,0,1),h.up.set(0,1,0),h.lookAt(0,0,-1);else if(e===ql)r.up.set(0,-1,0),r.lookAt(-1,0,0),a.up.set(0,-1,0),a.lookAt(1,0,0),l.up.set(0,0,1),l.lookAt(0,1,0),u.up.set(0,0,-1),u.lookAt(0,-1,0),d.up.set(0,-1,0),d.lookAt(0,0,1),h.up.set(0,-1,0),h.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const p of t)this.add(p),p.updateMatrixWorld()}update(e,t){this.parent===null&&this.updateMatrixWorld();const{renderTarget:r,activeMipmapLevel:a}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[l,u,d,h,p,g]=this.children,x=e.getRenderTarget(),_=e.getActiveCubeFace(),S=e.getActiveMipmapLevel(),E=e.xr.enabled;e.xr.enabled=!1;const w=r.texture.generateMipmaps;r.texture.generateMipmaps=!1,e.setRenderTarget(r,0,a),e.render(t,l),e.setRenderTarget(r,1,a),e.render(t,u),e.setRenderTarget(r,2,a),e.render(t,d),e.setRenderTarget(r,3,a),e.render(t,h),e.setRenderTarget(r,4,a),e.render(t,p),r.texture.generateMipmaps=w,e.setRenderTarget(r,5,a),e.render(t,g),e.setRenderTarget(x,_,S),e.xr.enabled=E,r.texture.needsPMREMUpdate=!0}}class tg extends zn{constructor(e,t,r,a,l,u,d,h,p,g){e=e!==void 0?e:[],t=t!==void 0?t:to,super(e,t,r,a,l,u,d,h,p,g),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class by extends as{constructor(e=1,t={}){super(e,e,t),this.isWebGLCubeRenderTarget=!0;const r={width:e,height:e,depth:1},a=[r,r,r,r,r,r];this.texture=new tg(a,t.mapping,t.wrapS,t.wrapT,t.magFilter,t.minFilter,t.format,t.type,t.anisotropy,t.colorSpace),this.texture.isRenderTargetTexture=!0,this.texture.generateMipmaps=t.generateMipmaps!==void 0?t.generateMipmaps:!1,this.texture.minFilter=t.minFilter!==void 0?t.minFilter:Ei}fromEquirectangularTexture(e,t){this.texture.type=t.type,this.texture.colorSpace=t.colorSpace,this.texture.generateMipmaps=t.generateMipmaps,this.texture.minFilter=t.minFilter,this.texture.magFilter=t.magFilter;const r={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},a=new mi(5,5,5),l=new Pr({name:"CubemapFromEquirect",uniforms:oo(r.uniforms),vertexShader:r.vertexShader,fragmentShader:r.fragmentShader,side:On,blending:Ar});l.uniforms.tEquirect.value=t;const u=new Tt(a,l),d=t.minFilter;return t.minFilter===ss&&(t.minFilter=Ei),new Ty(1,10,this).update(e,u),t.minFilter=d,u.geometry.dispose(),u.material.dispose(),this}clear(e,t,r,a){const l=e.getRenderTarget();for(let u=0;u<6;u++)e.setRenderTarget(this,u),e.clear(t,r,a);e.setRenderTarget(l)}}class Mf{constructor(e,t=25e-5){this.isFogExp2=!0,this.name="",this.color=new yt(e),this.density=t}clone(){return new Mf(this.color,this.density)}toJSON(){return{type:"FogExp2",name:this.name,color:this.color.getHex(),density:this.density}}}class Ay extends un{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new Ti,this.environmentIntensity=1,this.environmentRotation=new Ti,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,t){return super.copy(e,t),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const t=super.toJSON(e);return this.fog!==null&&(t.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(t.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(t.object.backgroundIntensity=this.backgroundIntensity),t.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(t.object.environmentIntensity=this.environmentIntensity),t.object.environmentRotation=this.environmentRotation.toArray(),t}}const ld=new K,Cy=new K,Ry=new ht;class es{constructor(e=new K(1,0,0),t=0){this.isPlane=!0,this.normal=e,this.constant=t}set(e,t){return this.normal.copy(e),this.constant=t,this}setComponents(e,t,r,a){return this.normal.set(e,t,r),this.constant=a,this}setFromNormalAndCoplanarPoint(e,t){return this.normal.copy(e),this.constant=-t.dot(this.normal),this}setFromCoplanarPoints(e,t,r){const a=ld.subVectors(r,t).cross(Cy.subVectors(e,t)).normalize();return this.setFromNormalAndCoplanarPoint(a,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,t){return t.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,t){const r=e.delta(ld),a=this.normal.dot(r);if(a===0)return this.distanceToPoint(e.start)===0?t.copy(e.start):null;const l=-(e.start.dot(this.normal)+this.constant)/a;return l<0||l>1?null:t.copy(e.start).addScaledVector(r,l)}intersectsLine(e){const t=this.distanceToPoint(e.start),r=this.distanceToPoint(e.end);return t<0&&r>0||r<0&&t>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,t){const r=t||Ry.getNormalMatrix(e),a=this.coplanarPoint(ld).applyMatrix4(e),l=this.normal.applyMatrix3(r).normalize();return this.constant=-a.dot(l),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const Zr=new ic,Rl=new K;class Ef{constructor(e=new es,t=new es,r=new es,a=new es,l=new es,u=new es){this.planes=[e,t,r,a,l,u]}set(e,t,r,a,l,u){const d=this.planes;return d[0].copy(e),d[1].copy(t),d[2].copy(r),d[3].copy(a),d[4].copy(l),d[5].copy(u),this}copy(e){const t=this.planes;for(let r=0;r<6;r++)t[r].copy(e.planes[r]);return this}setFromProjectionMatrix(e,t=Xi){const r=this.planes,a=e.elements,l=a[0],u=a[1],d=a[2],h=a[3],p=a[4],g=a[5],x=a[6],_=a[7],S=a[8],E=a[9],w=a[10],y=a[11],v=a[12],P=a[13],D=a[14],R=a[15];if(r[0].setComponents(h-l,_-p,y-S,R-v).normalize(),r[1].setComponents(h+l,_+p,y+S,R+v).normalize(),r[2].setComponents(h+u,_+g,y+E,R+P).normalize(),r[3].setComponents(h-u,_-g,y-E,R-P).normalize(),r[4].setComponents(h-d,_-x,y-w,R-D).normalize(),t===Xi)r[5].setComponents(h+d,_+x,y+w,R+D).normalize();else if(t===ql)r[5].setComponents(d,x,w,D).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+t);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),Zr.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const t=e.geometry;t.boundingSphere===null&&t.computeBoundingSphere(),Zr.copy(t.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(Zr)}intersectsSprite(e){return Zr.center.set(0,0,0),Zr.radius=.7071067811865476,Zr.applyMatrix4(e.matrixWorld),this.intersectsSphere(Zr)}intersectsSphere(e){const t=this.planes,r=e.center,a=-e.radius;for(let l=0;l<6;l++)if(t[l].distanceToPoint(r)<a)return!1;return!0}intersectsBox(e){const t=this.planes;for(let r=0;r<6;r++){const a=t[r];if(Rl.x=a.normal.x>0?e.max.x:e.min.x,Rl.y=a.normal.y>0?e.max.y:e.min.y,Rl.z=a.normal.z>0?e.max.z:e.min.z,a.distanceToPoint(Rl)<0)return!1}return!0}containsPoint(e){const t=this.planes;for(let r=0;r<6;r++)if(t[r].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}class ni extends co{constructor(e){super(),this.isLineBasicMaterial=!0,this.type="LineBasicMaterial",this.color=new yt(16777215),this.map=null,this.linewidth=1,this.linecap="round",this.linejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.linewidth=e.linewidth,this.linecap=e.linecap,this.linejoin=e.linejoin,this.fog=e.fog,this}}const Zl=new K,Jl=new K,Fm=new Vt,$o=new $0,Pl=new ic,cd=new K,km=new K;class Tr extends un{constructor(e=new Yt,t=new ni){super(),this.isLine=!0,this.type="Line",this.geometry=e,this.material=t,this.updateMorphTargets()}copy(e,t){return super.copy(e,t),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}computeLineDistances(){const e=this.geometry;if(e.index===null){const t=e.attributes.position,r=[0];for(let a=1,l=t.count;a<l;a++)Zl.fromBufferAttribute(t,a-1),Jl.fromBufferAttribute(t,a),r[a]=r[a-1],r[a]+=Zl.distanceTo(Jl);e.setAttribute("lineDistance",new Ft(r,1))}else console.warn("THREE.Line.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}raycast(e,t){const r=this.geometry,a=this.matrixWorld,l=e.params.Line.threshold,u=r.drawRange;if(r.boundingSphere===null&&r.computeBoundingSphere(),Pl.copy(r.boundingSphere),Pl.applyMatrix4(a),Pl.radius+=l,e.ray.intersectsSphere(Pl)===!1)return;Fm.copy(a).invert(),$o.copy(e.ray).applyMatrix4(Fm);const d=l/((this.scale.x+this.scale.y+this.scale.z)/3),h=d*d,p=this.isLineSegments?2:1,g=r.index,_=r.attributes.position;if(g!==null){const S=Math.max(0,u.start),E=Math.min(g.count,u.start+u.count);for(let w=S,y=E-1;w<y;w+=p){const v=g.getX(w),P=g.getX(w+1),D=Nl(this,e,$o,h,v,P);D&&t.push(D)}if(this.isLineLoop){const w=g.getX(E-1),y=g.getX(S),v=Nl(this,e,$o,h,w,y);v&&t.push(v)}}else{const S=Math.max(0,u.start),E=Math.min(_.count,u.start+u.count);for(let w=S,y=E-1;w<y;w+=p){const v=Nl(this,e,$o,h,w,w+1);v&&t.push(v)}if(this.isLineLoop){const w=Nl(this,e,$o,h,E-1,S);w&&t.push(w)}}}updateMorphTargets(){const t=this.geometry.morphAttributes,r=Object.keys(t);if(r.length>0){const a=t[r[0]];if(a!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let l=0,u=a.length;l<u;l++){const d=a[l].name||String(l);this.morphTargetInfluences.push(0),this.morphTargetDictionary[d]=l}}}}}function Nl(s,e,t,r,a,l){const u=s.geometry.attributes.position;if(Zl.fromBufferAttribute(u,a),Jl.fromBufferAttribute(u,l),t.distanceSqToSegment(Zl,Jl,cd,km)>r)return;cd.applyMatrix4(s.matrixWorld);const h=e.ray.origin.distanceTo(cd);if(!(h<e.near||h>e.far))return{distance:h,point:km.clone().applyMatrix4(s.matrixWorld),index:a,face:null,faceIndex:null,barycoord:null,object:s}}const Om=new K,zm=new K;class Ql extends Tr{constructor(e,t){super(e,t),this.isLineSegments=!0,this.type="LineSegments"}computeLineDistances(){const e=this.geometry;if(e.index===null){const t=e.attributes.position,r=[];for(let a=0,l=t.count;a<l;a+=2)Om.fromBufferAttribute(t,a),zm.fromBufferAttribute(t,a+1),r[a]=a===0?0:r[a-1],r[a+1]=r[a]+Om.distanceTo(zm);e.setAttribute("lineDistance",new Ft(r,1))}else console.warn("THREE.LineSegments.computeLineDistances(): Computation only possible with non-indexed BufferGeometry.");return this}}class Yi extends un{constructor(){super(),this.isGroup=!0,this.type="Group"}}class ng extends zn{constructor(e,t,r,a,l,u,d,h,p,g=Zs){if(g!==Zs&&g!==ro)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");r===void 0&&g===Zs&&(r=os),r===void 0&&g===ro&&(r=io),super(null,a,l,u,d,h,g,r,p),this.isDepthTexture=!0,this.image={width:e,height:t},this.magFilter=d!==void 0?d:gi,this.minFilter=h!==void 0?h:gi,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.compareFunction=e.compareFunction,this}toJSON(e){const t=super.toJSON(e);return this.compareFunction!==null&&(t.compareFunction=this.compareFunction),t}}class bi{constructor(){this.type="Curve",this.arcLengthDivisions=200}getPoint(){return console.warn("THREE.Curve: .getPoint() not implemented."),null}getPointAt(e,t){const r=this.getUtoTmapping(e);return this.getPoint(r,t)}getPoints(e=5){const t=[];for(let r=0;r<=e;r++)t.push(this.getPoint(r/e));return t}getSpacedPoints(e=5){const t=[];for(let r=0;r<=e;r++)t.push(this.getPointAt(r/e));return t}getLength(){const e=this.getLengths();return e[e.length-1]}getLengths(e=this.arcLengthDivisions){if(this.cacheArcLengths&&this.cacheArcLengths.length===e+1&&!this.needsUpdate)return this.cacheArcLengths;this.needsUpdate=!1;const t=[];let r,a=this.getPoint(0),l=0;t.push(0);for(let u=1;u<=e;u++)r=this.getPoint(u/e),l+=r.distanceTo(a),t.push(l),a=r;return this.cacheArcLengths=t,t}updateArcLengths(){this.needsUpdate=!0,this.getLengths()}getUtoTmapping(e,t){const r=this.getLengths();let a=0;const l=r.length;let u;t?u=t:u=e*r[l-1];let d=0,h=l-1,p;for(;d<=h;)if(a=Math.floor(d+(h-d)/2),p=r[a]-u,p<0)d=a+1;else if(p>0)h=a-1;else{h=a;break}if(a=h,r[a]===u)return a/(l-1);const g=r[a],_=r[a+1]-g,S=(u-g)/_;return(a+S)/(l-1)}getTangent(e,t){let a=e-1e-4,l=e+1e-4;a<0&&(a=0),l>1&&(l=1);const u=this.getPoint(a),d=this.getPoint(l),h=t||(u.isVector2?new Ke:new K);return h.copy(d).sub(u).normalize(),h}getTangentAt(e,t){const r=this.getUtoTmapping(e);return this.getTangent(r,t)}computeFrenetFrames(e,t){const r=new K,a=[],l=[],u=[],d=new K,h=new Vt;for(let S=0;S<=e;S++){const E=S/e;a[S]=this.getTangentAt(E,new K)}l[0]=new K,u[0]=new K;let p=Number.MAX_VALUE;const g=Math.abs(a[0].x),x=Math.abs(a[0].y),_=Math.abs(a[0].z);g<=p&&(p=g,r.set(1,0,0)),x<=p&&(p=x,r.set(0,1,0)),_<=p&&r.set(0,0,1),d.crossVectors(a[0],r).normalize(),l[0].crossVectors(a[0],d),u[0].crossVectors(a[0],l[0]);for(let S=1;S<=e;S++){if(l[S]=l[S-1].clone(),u[S]=u[S-1].clone(),d.crossVectors(a[S-1],a[S]),d.length()>Number.EPSILON){d.normalize();const E=Math.acos(vt(a[S-1].dot(a[S]),-1,1));l[S].applyMatrix4(h.makeRotationAxis(d,E))}u[S].crossVectors(a[S],l[S])}if(t===!0){let S=Math.acos(vt(l[0].dot(l[e]),-1,1));S/=e,a[0].dot(d.crossVectors(l[0],l[e]))>0&&(S=-S);for(let E=1;E<=e;E++)l[E].applyMatrix4(h.makeRotationAxis(a[E],S*E)),u[E].crossVectors(a[E],l[E])}return{tangents:a,normals:l,binormals:u}}clone(){return new this.constructor().copy(this)}copy(e){return this.arcLengthDivisions=e.arcLengthDivisions,this}toJSON(){const e={metadata:{version:4.6,type:"Curve",generator:"Curve.toJSON"}};return e.arcLengthDivisions=this.arcLengthDivisions,e.type=this.type,e}fromJSON(e){return this.arcLengthDivisions=e.arcLengthDivisions,this}}class wf extends bi{constructor(e=0,t=0,r=1,a=1,l=0,u=Math.PI*2,d=!1,h=0){super(),this.isEllipseCurve=!0,this.type="EllipseCurve",this.aX=e,this.aY=t,this.xRadius=r,this.yRadius=a,this.aStartAngle=l,this.aEndAngle=u,this.aClockwise=d,this.aRotation=h}getPoint(e,t=new Ke){const r=t,a=Math.PI*2;let l=this.aEndAngle-this.aStartAngle;const u=Math.abs(l)<Number.EPSILON;for(;l<0;)l+=a;for(;l>a;)l-=a;l<Number.EPSILON&&(u?l=0:l=a),this.aClockwise===!0&&!u&&(l===a?l=-a:l=l-a);const d=this.aStartAngle+e*l;let h=this.aX+this.xRadius*Math.cos(d),p=this.aY+this.yRadius*Math.sin(d);if(this.aRotation!==0){const g=Math.cos(this.aRotation),x=Math.sin(this.aRotation),_=h-this.aX,S=p-this.aY;h=_*g-S*x+this.aX,p=_*x+S*g+this.aY}return r.set(h,p)}copy(e){return super.copy(e),this.aX=e.aX,this.aY=e.aY,this.xRadius=e.xRadius,this.yRadius=e.yRadius,this.aStartAngle=e.aStartAngle,this.aEndAngle=e.aEndAngle,this.aClockwise=e.aClockwise,this.aRotation=e.aRotation,this}toJSON(){const e=super.toJSON();return e.aX=this.aX,e.aY=this.aY,e.xRadius=this.xRadius,e.yRadius=this.yRadius,e.aStartAngle=this.aStartAngle,e.aEndAngle=this.aEndAngle,e.aClockwise=this.aClockwise,e.aRotation=this.aRotation,e}fromJSON(e){return super.fromJSON(e),this.aX=e.aX,this.aY=e.aY,this.xRadius=e.xRadius,this.yRadius=e.yRadius,this.aStartAngle=e.aStartAngle,this.aEndAngle=e.aEndAngle,this.aClockwise=e.aClockwise,this.aRotation=e.aRotation,this}}class Py extends wf{constructor(e,t,r,a,l,u){super(e,t,r,r,a,l,u),this.isArcCurve=!0,this.type="ArcCurve"}}function Tf(){let s=0,e=0,t=0,r=0;function a(l,u,d,h){s=l,e=d,t=-3*l+3*u-2*d-h,r=2*l-2*u+d+h}return{initCatmullRom:function(l,u,d,h,p){a(u,d,p*(d-l),p*(h-u))},initNonuniformCatmullRom:function(l,u,d,h,p,g,x){let _=(u-l)/p-(d-l)/(p+g)+(d-u)/g,S=(d-u)/g-(h-u)/(g+x)+(h-d)/x;_*=g,S*=g,a(u,d,_,S)},calc:function(l){const u=l*l,d=u*l;return s+e*l+t*u+r*d}}}const Ll=new K,ud=new Tf,dd=new Tf,fd=new Tf;class Ny extends bi{constructor(e=[],t=!1,r="centripetal",a=.5){super(),this.isCatmullRomCurve3=!0,this.type="CatmullRomCurve3",this.points=e,this.closed=t,this.curveType=r,this.tension=a}getPoint(e,t=new K){const r=t,a=this.points,l=a.length,u=(l-(this.closed?0:1))*e;let d=Math.floor(u),h=u-d;this.closed?d+=d>0?0:(Math.floor(Math.abs(d)/l)+1)*l:h===0&&d===l-1&&(d=l-2,h=1);let p,g;this.closed||d>0?p=a[(d-1)%l]:(Ll.subVectors(a[0],a[1]).add(a[0]),p=Ll);const x=a[d%l],_=a[(d+1)%l];if(this.closed||d+2<l?g=a[(d+2)%l]:(Ll.subVectors(a[l-1],a[l-2]).add(a[l-1]),g=Ll),this.curveType==="centripetal"||this.curveType==="chordal"){const S=this.curveType==="chordal"?.5:.25;let E=Math.pow(p.distanceToSquared(x),S),w=Math.pow(x.distanceToSquared(_),S),y=Math.pow(_.distanceToSquared(g),S);w<1e-4&&(w=1),E<1e-4&&(E=w),y<1e-4&&(y=w),ud.initNonuniformCatmullRom(p.x,x.x,_.x,g.x,E,w,y),dd.initNonuniformCatmullRom(p.y,x.y,_.y,g.y,E,w,y),fd.initNonuniformCatmullRom(p.z,x.z,_.z,g.z,E,w,y)}else this.curveType==="catmullrom"&&(ud.initCatmullRom(p.x,x.x,_.x,g.x,this.tension),dd.initCatmullRom(p.y,x.y,_.y,g.y,this.tension),fd.initCatmullRom(p.z,x.z,_.z,g.z,this.tension));return r.set(ud.calc(h),dd.calc(h),fd.calc(h)),r}copy(e){super.copy(e),this.points=[];for(let t=0,r=e.points.length;t<r;t++){const a=e.points[t];this.points.push(a.clone())}return this.closed=e.closed,this.curveType=e.curveType,this.tension=e.tension,this}toJSON(){const e=super.toJSON();e.points=[];for(let t=0,r=this.points.length;t<r;t++){const a=this.points[t];e.points.push(a.toArray())}return e.closed=this.closed,e.curveType=this.curveType,e.tension=this.tension,e}fromJSON(e){super.fromJSON(e),this.points=[];for(let t=0,r=e.points.length;t<r;t++){const a=e.points[t];this.points.push(new K().fromArray(a))}return this.closed=e.closed,this.curveType=e.curveType,this.tension=e.tension,this}}function Bm(s,e,t,r,a){const l=(r-e)*.5,u=(a-t)*.5,d=s*s,h=s*d;return(2*t-2*r+l+u)*h+(-3*t+3*r-2*l-u)*d+l*s+t}function Ly(s,e){const t=1-s;return t*t*e}function Dy(s,e){return 2*(1-s)*s*e}function Iy(s,e){return s*s*e}function Jo(s,e,t,r){return Ly(s,e)+Dy(s,t)+Iy(s,r)}function Uy(s,e){const t=1-s;return t*t*t*e}function Fy(s,e){const t=1-s;return 3*t*t*s*e}function ky(s,e){return 3*(1-s)*s*s*e}function Oy(s,e){return s*s*s*e}function Qo(s,e,t,r,a){return Uy(s,e)+Fy(s,t)+ky(s,r)+Oy(s,a)}class ig extends bi{constructor(e=new Ke,t=new Ke,r=new Ke,a=new Ke){super(),this.isCubicBezierCurve=!0,this.type="CubicBezierCurve",this.v0=e,this.v1=t,this.v2=r,this.v3=a}getPoint(e,t=new Ke){const r=t,a=this.v0,l=this.v1,u=this.v2,d=this.v3;return r.set(Qo(e,a.x,l.x,u.x,d.x),Qo(e,a.y,l.y,u.y,d.y)),r}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this.v3.copy(e.v3),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e.v3=this.v3.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this.v3.fromArray(e.v3),this}}class zy extends bi{constructor(e=new K,t=new K,r=new K,a=new K){super(),this.isCubicBezierCurve3=!0,this.type="CubicBezierCurve3",this.v0=e,this.v1=t,this.v2=r,this.v3=a}getPoint(e,t=new K){const r=t,a=this.v0,l=this.v1,u=this.v2,d=this.v3;return r.set(Qo(e,a.x,l.x,u.x,d.x),Qo(e,a.y,l.y,u.y,d.y),Qo(e,a.z,l.z,u.z,d.z)),r}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this.v3.copy(e.v3),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e.v3=this.v3.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this.v3.fromArray(e.v3),this}}class rg extends bi{constructor(e=new Ke,t=new Ke){super(),this.isLineCurve=!0,this.type="LineCurve",this.v1=e,this.v2=t}getPoint(e,t=new Ke){const r=t;return e===1?r.copy(this.v2):(r.copy(this.v2).sub(this.v1),r.multiplyScalar(e).add(this.v1)),r}getPointAt(e,t){return this.getPoint(e,t)}getTangent(e,t=new Ke){return t.subVectors(this.v2,this.v1).normalize()}getTangentAt(e,t){return this.getTangent(e,t)}copy(e){return super.copy(e),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class By extends bi{constructor(e=new K,t=new K){super(),this.isLineCurve3=!0,this.type="LineCurve3",this.v1=e,this.v2=t}getPoint(e,t=new K){const r=t;return e===1?r.copy(this.v2):(r.copy(this.v2).sub(this.v1),r.multiplyScalar(e).add(this.v1)),r}getPointAt(e,t){return this.getPoint(e,t)}getTangent(e,t=new K){return t.subVectors(this.v2,this.v1).normalize()}getTangentAt(e,t){return this.getTangent(e,t)}copy(e){return super.copy(e),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class sg extends bi{constructor(e=new Ke,t=new Ke,r=new Ke){super(),this.isQuadraticBezierCurve=!0,this.type="QuadraticBezierCurve",this.v0=e,this.v1=t,this.v2=r}getPoint(e,t=new Ke){const r=t,a=this.v0,l=this.v1,u=this.v2;return r.set(Jo(e,a.x,l.x,u.x),Jo(e,a.y,l.y,u.y)),r}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class Hy extends bi{constructor(e=new K,t=new K,r=new K){super(),this.isQuadraticBezierCurve3=!0,this.type="QuadraticBezierCurve3",this.v0=e,this.v1=t,this.v2=r}getPoint(e,t=new K){const r=t,a=this.v0,l=this.v1,u=this.v2;return r.set(Jo(e,a.x,l.x,u.x),Jo(e,a.y,l.y,u.y),Jo(e,a.z,l.z,u.z)),r}copy(e){return super.copy(e),this.v0.copy(e.v0),this.v1.copy(e.v1),this.v2.copy(e.v2),this}toJSON(){const e=super.toJSON();return e.v0=this.v0.toArray(),e.v1=this.v1.toArray(),e.v2=this.v2.toArray(),e}fromJSON(e){return super.fromJSON(e),this.v0.fromArray(e.v0),this.v1.fromArray(e.v1),this.v2.fromArray(e.v2),this}}class og extends bi{constructor(e=[]){super(),this.isSplineCurve=!0,this.type="SplineCurve",this.points=e}getPoint(e,t=new Ke){const r=t,a=this.points,l=(a.length-1)*e,u=Math.floor(l),d=l-u,h=a[u===0?u:u-1],p=a[u],g=a[u>a.length-2?a.length-1:u+1],x=a[u>a.length-3?a.length-1:u+2];return r.set(Bm(d,h.x,p.x,g.x,x.x),Bm(d,h.y,p.y,g.y,x.y)),r}copy(e){super.copy(e),this.points=[];for(let t=0,r=e.points.length;t<r;t++){const a=e.points[t];this.points.push(a.clone())}return this}toJSON(){const e=super.toJSON();e.points=[];for(let t=0,r=this.points.length;t<r;t++){const a=this.points[t];e.points.push(a.toArray())}return e}fromJSON(e){super.fromJSON(e),this.points=[];for(let t=0,r=e.points.length;t<r;t++){const a=e.points[t];this.points.push(new Ke().fromArray(a))}return this}}var Hm=Object.freeze({__proto__:null,ArcCurve:Py,CatmullRomCurve3:Ny,CubicBezierCurve:ig,CubicBezierCurve3:zy,EllipseCurve:wf,LineCurve:rg,LineCurve3:By,QuadraticBezierCurve:sg,QuadraticBezierCurve3:Hy,SplineCurve:og});class Vy extends bi{constructor(){super(),this.type="CurvePath",this.curves=[],this.autoClose=!1}add(e){this.curves.push(e)}closePath(){const e=this.curves[0].getPoint(0),t=this.curves[this.curves.length-1].getPoint(1);if(!e.equals(t)){const r=e.isVector2===!0?"LineCurve":"LineCurve3";this.curves.push(new Hm[r](t,e))}return this}getPoint(e,t){const r=e*this.getLength(),a=this.getCurveLengths();let l=0;for(;l<a.length;){if(a[l]>=r){const u=a[l]-r,d=this.curves[l],h=d.getLength(),p=h===0?0:1-u/h;return d.getPointAt(p,t)}l++}return null}getLength(){const e=this.getCurveLengths();return e[e.length-1]}updateArcLengths(){this.needsUpdate=!0,this.cacheLengths=null,this.getCurveLengths()}getCurveLengths(){if(this.cacheLengths&&this.cacheLengths.length===this.curves.length)return this.cacheLengths;const e=[];let t=0;for(let r=0,a=this.curves.length;r<a;r++)t+=this.curves[r].getLength(),e.push(t);return this.cacheLengths=e,e}getSpacedPoints(e=40){const t=[];for(let r=0;r<=e;r++)t.push(this.getPoint(r/e));return this.autoClose&&t.push(t[0]),t}getPoints(e=12){const t=[];let r;for(let a=0,l=this.curves;a<l.length;a++){const u=l[a],d=u.isEllipseCurve?e*2:u.isLineCurve||u.isLineCurve3?1:u.isSplineCurve?e*u.points.length:e,h=u.getPoints(d);for(let p=0;p<h.length;p++){const g=h[p];r&&r.equals(g)||(t.push(g),r=g)}}return this.autoClose&&t.length>1&&!t[t.length-1].equals(t[0])&&t.push(t[0]),t}copy(e){super.copy(e),this.curves=[];for(let t=0,r=e.curves.length;t<r;t++){const a=e.curves[t];this.curves.push(a.clone())}return this.autoClose=e.autoClose,this}toJSON(){const e=super.toJSON();e.autoClose=this.autoClose,e.curves=[];for(let t=0,r=this.curves.length;t<r;t++){const a=this.curves[t];e.curves.push(a.toJSON())}return e}fromJSON(e){super.fromJSON(e),this.autoClose=e.autoClose,this.curves=[];for(let t=0,r=e.curves.length;t<r;t++){const a=e.curves[t];this.curves.push(new Hm[a.type]().fromJSON(a))}return this}}class Gy extends Vy{constructor(e){super(),this.type="Path",this.currentPoint=new Ke,e&&this.setFromPoints(e)}setFromPoints(e){this.moveTo(e[0].x,e[0].y);for(let t=1,r=e.length;t<r;t++)this.lineTo(e[t].x,e[t].y);return this}moveTo(e,t){return this.currentPoint.set(e,t),this}lineTo(e,t){const r=new rg(this.currentPoint.clone(),new Ke(e,t));return this.curves.push(r),this.currentPoint.set(e,t),this}quadraticCurveTo(e,t,r,a){const l=new sg(this.currentPoint.clone(),new Ke(e,t),new Ke(r,a));return this.curves.push(l),this.currentPoint.set(r,a),this}bezierCurveTo(e,t,r,a,l,u){const d=new ig(this.currentPoint.clone(),new Ke(e,t),new Ke(r,a),new Ke(l,u));return this.curves.push(d),this.currentPoint.set(l,u),this}splineThru(e){const t=[this.currentPoint.clone()].concat(e),r=new og(t);return this.curves.push(r),this.currentPoint.copy(e[e.length-1]),this}arc(e,t,r,a,l,u){const d=this.currentPoint.x,h=this.currentPoint.y;return this.absarc(e+d,t+h,r,a,l,u),this}absarc(e,t,r,a,l,u){return this.absellipse(e,t,r,r,a,l,u),this}ellipse(e,t,r,a,l,u,d,h){const p=this.currentPoint.x,g=this.currentPoint.y;return this.absellipse(e+p,t+g,r,a,l,u,d,h),this}absellipse(e,t,r,a,l,u,d,h){const p=new wf(e,t,r,a,l,u,d,h);if(this.curves.length>0){const x=p.getPoint(0);x.equals(this.currentPoint)||this.lineTo(x.x,x.y)}this.curves.push(p);const g=p.getPoint(1);return this.currentPoint.copy(g),this}copy(e){return super.copy(e),this.currentPoint.copy(e.currentPoint),this}toJSON(){const e=super.toJSON();return e.currentPoint=this.currentPoint.toArray(),e}fromJSON(e){return super.fromJSON(e),this.currentPoint.fromArray(e.currentPoint),this}}class bf extends Yt{constructor(e=[new Ke(0,-.5),new Ke(.5,0),new Ke(0,.5)],t=12,r=0,a=Math.PI*2){super(),this.type="LatheGeometry",this.parameters={points:e,segments:t,phiStart:r,phiLength:a},t=Math.floor(t),a=vt(a,0,Math.PI*2);const l=[],u=[],d=[],h=[],p=[],g=1/t,x=new K,_=new Ke,S=new K,E=new K,w=new K;let y=0,v=0;for(let P=0;P<=e.length-1;P++)switch(P){case 0:y=e[P+1].x-e[P].x,v=e[P+1].y-e[P].y,S.x=v*1,S.y=-y,S.z=v*0,w.copy(S),S.normalize(),h.push(S.x,S.y,S.z);break;case e.length-1:h.push(w.x,w.y,w.z);break;default:y=e[P+1].x-e[P].x,v=e[P+1].y-e[P].y,S.x=v*1,S.y=-y,S.z=v*0,E.copy(S),S.x+=w.x,S.y+=w.y,S.z+=w.z,S.normalize(),h.push(S.x,S.y,S.z),w.copy(E)}for(let P=0;P<=t;P++){const D=r+P*g*a,R=Math.sin(D),F=Math.cos(D);for(let I=0;I<=e.length-1;I++){x.x=e[I].x*R,x.y=e[I].y,x.z=e[I].x*F,u.push(x.x,x.y,x.z),_.x=P/t,_.y=I/(e.length-1),d.push(_.x,_.y);const k=h[3*I+0]*R,j=h[3*I+1],N=h[3*I+0]*F;p.push(k,j,N)}}for(let P=0;P<t;P++)for(let D=0;D<e.length-1;D++){const R=D+P*e.length,F=R,I=R+e.length,k=R+e.length+1,j=R+1;l.push(F,I,j),l.push(k,j,I)}this.setIndex(l),this.setAttribute("position",new Ft(u,3)),this.setAttribute("uv",new Ft(d,2)),this.setAttribute("normal",new Ft(p,3))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new bf(e.points,e.segments,e.phiStart,e.phiLength)}}class Af extends bf{constructor(e=1,t=1,r=4,a=8){const l=new Gy;l.absarc(0,-t/2,e,Math.PI*1.5,0),l.absarc(0,t/2,e,0,Math.PI*.5),super(l.getPoints(r),a),this.type="CapsuleGeometry",this.parameters={radius:e,length:t,capSegments:r,radialSegments:a}}static fromJSON(e){return new Af(e.radius,e.length,e.capSegments,e.radialSegments)}}class qi extends Yt{constructor(e=1,t=1,r=1,a=32,l=1,u=!1,d=0,h=Math.PI*2){super(),this.type="CylinderGeometry",this.parameters={radiusTop:e,radiusBottom:t,height:r,radialSegments:a,heightSegments:l,openEnded:u,thetaStart:d,thetaLength:h};const p=this;a=Math.floor(a),l=Math.floor(l);const g=[],x=[],_=[],S=[];let E=0;const w=[],y=r/2;let v=0;P(),u===!1&&(e>0&&D(!0),t>0&&D(!1)),this.setIndex(g),this.setAttribute("position",new Ft(x,3)),this.setAttribute("normal",new Ft(_,3)),this.setAttribute("uv",new Ft(S,2));function P(){const R=new K,F=new K;let I=0;const k=(t-e)/r;for(let j=0;j<=l;j++){const N=[],A=j/l,V=A*(t-e)+e;for(let B=0;B<=a;B++){const Y=B/a,ee=Y*h+d,ce=Math.sin(ee),W=Math.cos(ee);F.x=V*ce,F.y=-A*r+y,F.z=V*W,x.push(F.x,F.y,F.z),R.set(ce,k,W).normalize(),_.push(R.x,R.y,R.z),S.push(Y,1-A),N.push(E++)}w.push(N)}for(let j=0;j<a;j++)for(let N=0;N<l;N++){const A=w[N][j],V=w[N+1][j],B=w[N+1][j+1],Y=w[N][j+1];(e>0||N!==0)&&(g.push(A,V,Y),I+=3),(t>0||N!==l-1)&&(g.push(V,B,Y),I+=3)}p.addGroup(v,I,0),v+=I}function D(R){const F=E,I=new Ke,k=new K;let j=0;const N=R===!0?e:t,A=R===!0?1:-1;for(let B=1;B<=a;B++)x.push(0,y*A,0),_.push(0,A,0),S.push(.5,.5),E++;const V=E;for(let B=0;B<=a;B++){const ee=B/a*h+d,ce=Math.cos(ee),W=Math.sin(ee);k.x=N*W,k.y=y*A,k.z=N*ce,x.push(k.x,k.y,k.z),_.push(0,A,0),I.x=ce*.5+.5,I.y=W*.5*A+.5,S.push(I.x,I.y),E++}for(let B=0;B<a;B++){const Y=F+B,ee=V+B;R===!0?g.push(ee,ee+1,Y):g.push(ee+1,ee,Y),j+=3}p.addGroup(v,j,R===!0?1:2),v+=j}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new qi(e.radiusTop,e.radiusBottom,e.height,e.radialSegments,e.heightSegments,e.openEnded,e.thetaStart,e.thetaLength)}}class Cf extends qi{constructor(e=1,t=1,r=32,a=1,l=!1,u=0,d=Math.PI*2){super(0,e,t,r,a,l,u,d),this.type="ConeGeometry",this.parameters={radius:e,height:t,radialSegments:r,heightSegments:a,openEnded:l,thetaStart:u,thetaLength:d}}static fromJSON(e){return new Cf(e.radius,e.height,e.radialSegments,e.heightSegments,e.openEnded,e.thetaStart,e.thetaLength)}}const Dl=new K,Il=new K,hd=new K,Ul=new ii;class uf extends Yt{constructor(e=null,t=1){if(super(),this.type="EdgesGeometry",this.parameters={geometry:e,thresholdAngle:t},e!==null){const a=Math.pow(10,4),l=Math.cos(Js*t),u=e.getIndex(),d=e.getAttribute("position"),h=u?u.count:d.count,p=[0,0,0],g=["a","b","c"],x=new Array(3),_={},S=[];for(let E=0;E<h;E+=3){u?(p[0]=u.getX(E),p[1]=u.getX(E+1),p[2]=u.getX(E+2)):(p[0]=E,p[1]=E+1,p[2]=E+2);const{a:w,b:y,c:v}=Ul;if(w.fromBufferAttribute(d,p[0]),y.fromBufferAttribute(d,p[1]),v.fromBufferAttribute(d,p[2]),Ul.getNormal(hd),x[0]=`${Math.round(w.x*a)},${Math.round(w.y*a)},${Math.round(w.z*a)}`,x[1]=`${Math.round(y.x*a)},${Math.round(y.y*a)},${Math.round(y.z*a)}`,x[2]=`${Math.round(v.x*a)},${Math.round(v.y*a)},${Math.round(v.z*a)}`,!(x[0]===x[1]||x[1]===x[2]||x[2]===x[0]))for(let P=0;P<3;P++){const D=(P+1)%3,R=x[P],F=x[D],I=Ul[g[P]],k=Ul[g[D]],j=`${R}_${F}`,N=`${F}_${R}`;N in _&&_[N]?(hd.dot(_[N].normal)<=l&&(S.push(I.x,I.y,I.z),S.push(k.x,k.y,k.z)),_[N]=null):j in _||(_[j]={index0:p[P],index1:p[D],normal:hd.clone()})}}for(const E in _)if(_[E]){const{index0:w,index1:y}=_[E];Dl.fromBufferAttribute(d,w),Il.fromBufferAttribute(d,y),S.push(Dl.x,Dl.y,Dl.z),S.push(Il.x,Il.y,Il.z)}this.setAttribute("position",new Ft(S,3))}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}}class Nr extends Yt{constructor(e=1,t=1,r=1,a=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:t,widthSegments:r,heightSegments:a};const l=e/2,u=t/2,d=Math.floor(r),h=Math.floor(a),p=d+1,g=h+1,x=e/d,_=t/h,S=[],E=[],w=[],y=[];for(let v=0;v<g;v++){const P=v*_-u;for(let D=0;D<p;D++){const R=D*x-l;E.push(R,-P,0),w.push(0,0,1),y.push(D/d),y.push(1-v/h)}}for(let v=0;v<h;v++)for(let P=0;P<d;P++){const D=P+p*v,R=P+p*(v+1),F=P+1+p*(v+1),I=P+1+p*v;S.push(D,R,I),S.push(R,F,I)}this.setIndex(S),this.setAttribute("position",new Ft(E,3)),this.setAttribute("normal",new Ft(w,3)),this.setAttribute("uv",new Ft(y,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Nr(e.width,e.height,e.widthSegments,e.heightSegments)}}class ec extends Yt{constructor(e=.5,t=1,r=32,a=1,l=0,u=Math.PI*2){super(),this.type="RingGeometry",this.parameters={innerRadius:e,outerRadius:t,thetaSegments:r,phiSegments:a,thetaStart:l,thetaLength:u},r=Math.max(3,r),a=Math.max(1,a);const d=[],h=[],p=[],g=[];let x=e;const _=(t-e)/a,S=new K,E=new Ke;for(let w=0;w<=a;w++){for(let y=0;y<=r;y++){const v=l+y/r*u;S.x=x*Math.cos(v),S.y=x*Math.sin(v),h.push(S.x,S.y,S.z),p.push(0,0,1),E.x=(S.x/t+1)/2,E.y=(S.y/t+1)/2,g.push(E.x,E.y)}x+=_}for(let w=0;w<a;w++){const y=w*(r+1);for(let v=0;v<r;v++){const P=v+y,D=P,R=P+r+1,F=P+r+2,I=P+1;d.push(D,R,I),d.push(R,F,I)}}this.setIndex(d),this.setAttribute("position",new Ft(h,3)),this.setAttribute("normal",new Ft(p,3)),this.setAttribute("uv",new Ft(g,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new ec(e.innerRadius,e.outerRadius,e.thetaSegments,e.phiSegments,e.thetaStart,e.thetaLength)}}class tc extends Yt{constructor(e=1,t=32,r=16,a=0,l=Math.PI*2,u=0,d=Math.PI){super(),this.type="SphereGeometry",this.parameters={radius:e,widthSegments:t,heightSegments:r,phiStart:a,phiLength:l,thetaStart:u,thetaLength:d},t=Math.max(3,Math.floor(t)),r=Math.max(2,Math.floor(r));const h=Math.min(u+d,Math.PI);let p=0;const g=[],x=new K,_=new K,S=[],E=[],w=[],y=[];for(let v=0;v<=r;v++){const P=[],D=v/r;let R=0;v===0&&u===0?R=.5/t:v===r&&h===Math.PI&&(R=-.5/t);for(let F=0;F<=t;F++){const I=F/t;x.x=-e*Math.cos(a+I*l)*Math.sin(u+D*d),x.y=e*Math.cos(u+D*d),x.z=e*Math.sin(a+I*l)*Math.sin(u+D*d),E.push(x.x,x.y,x.z),_.copy(x).normalize(),w.push(_.x,_.y,_.z),y.push(I+R,1-D),P.push(p++)}g.push(P)}for(let v=0;v<r;v++)for(let P=0;P<t;P++){const D=g[v][P+1],R=g[v][P],F=g[v+1][P],I=g[v+1][P+1];(v!==0||u>0)&&S.push(D,R,I),(v!==r-1||h<Math.PI)&&S.push(R,F,I)}this.setIndex(S),this.setAttribute("position",new Ft(E,3)),this.setAttribute("normal",new Ft(w,3)),this.setAttribute("uv",new Ft(y,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new tc(e.radius,e.widthSegments,e.heightSegments,e.phiStart,e.phiLength,e.thetaStart,e.thetaLength)}}class ji extends co{constructor(e){super(),this.isMeshStandardMaterial=!0,this.type="MeshStandardMaterial",this.defines={STANDARD:""},this.color=new yt(16777215),this.roughness=1,this.metalness=0,this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.emissive=new yt(0),this.emissiveIntensity=1,this.emissiveMap=null,this.bumpMap=null,this.bumpScale=1,this.normalMap=null,this.normalMapType=G0,this.normalScale=new Ke(1,1),this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.roughnessMap=null,this.metalnessMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new Ti,this.envMapIntensity=1,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.flatShading=!1,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.defines={STANDARD:""},this.color.copy(e.color),this.roughness=e.roughness,this.metalness=e.metalness,this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.emissive.copy(e.emissive),this.emissiveMap=e.emissiveMap,this.emissiveIntensity=e.emissiveIntensity,this.bumpMap=e.bumpMap,this.bumpScale=e.bumpScale,this.normalMap=e.normalMap,this.normalMapType=e.normalMapType,this.normalScale.copy(e.normalScale),this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.roughnessMap=e.roughnessMap,this.metalnessMap=e.metalnessMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.envMapIntensity=e.envMapIntensity,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.flatShading=e.flatShading,this.fog=e.fog,this}}class jy extends co{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=R_,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class Wy extends co{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}class ag extends un{constructor(e,t=1){super(),this.isLight=!0,this.type="Light",this.color=new yt(e),this.intensity=t}dispose(){}copy(e,t){return super.copy(e,t),this.color.copy(e.color),this.intensity=e.intensity,this}toJSON(e){const t=super.toJSON(e);return t.object.color=this.color.getHex(),t.object.intensity=this.intensity,this.groundColor!==void 0&&(t.object.groundColor=this.groundColor.getHex()),this.distance!==void 0&&(t.object.distance=this.distance),this.angle!==void 0&&(t.object.angle=this.angle),this.decay!==void 0&&(t.object.decay=this.decay),this.penumbra!==void 0&&(t.object.penumbra=this.penumbra),this.shadow!==void 0&&(t.object.shadow=this.shadow.toJSON()),this.target!==void 0&&(t.object.target=this.target.uuid),t}}const pd=new Vt,Vm=new K,Gm=new K;class Xy{constructor(e){this.camera=e,this.intensity=1,this.bias=0,this.normalBias=0,this.radius=1,this.blurSamples=8,this.mapSize=new Ke(512,512),this.map=null,this.mapPass=null,this.matrix=new Vt,this.autoUpdate=!0,this.needsUpdate=!1,this._frustum=new Ef,this._frameExtents=new Ke(1,1),this._viewportCount=1,this._viewports=[new $t(0,0,1,1)]}getViewportCount(){return this._viewportCount}getFrustum(){return this._frustum}updateMatrices(e){const t=this.camera,r=this.matrix;Vm.setFromMatrixPosition(e.matrixWorld),t.position.copy(Vm),Gm.setFromMatrixPosition(e.target.matrixWorld),t.lookAt(Gm),t.updateMatrixWorld(),pd.multiplyMatrices(t.projectionMatrix,t.matrixWorldInverse),this._frustum.setFromProjectionMatrix(pd),r.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),r.multiply(pd)}getViewport(e){return this._viewports[e]}getFrameExtents(){return this._frameExtents}dispose(){this.map&&this.map.dispose(),this.mapPass&&this.mapPass.dispose()}copy(e){return this.camera=e.camera.clone(),this.intensity=e.intensity,this.bias=e.bias,this.radius=e.radius,this.mapSize.copy(e.mapSize),this}clone(){return new this.constructor().copy(this)}toJSON(){const e={};return this.intensity!==1&&(e.intensity=this.intensity),this.bias!==0&&(e.bias=this.bias),this.normalBias!==0&&(e.normalBias=this.normalBias),this.radius!==1&&(e.radius=this.radius),(this.mapSize.x!==512||this.mapSize.y!==512)&&(e.mapSize=this.mapSize.toArray()),e.camera=this.camera.toJSON(!1).object,delete e.camera.matrix,e}}class lg extends eg{constructor(e=-1,t=1,r=1,a=-1,l=.1,u=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=t,this.top=r,this.bottom=a,this.near=l,this.far=u,this.updateProjectionMatrix()}copy(e,t){return super.copy(e,t),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,t,r,a,l,u){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=t,this.view.offsetX=r,this.view.offsetY=a,this.view.width=l,this.view.height=u,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),t=(this.top-this.bottom)/(2*this.zoom),r=(this.right+this.left)/2,a=(this.top+this.bottom)/2;let l=r-e,u=r+e,d=a+t,h=a-t;if(this.view!==null&&this.view.enabled){const p=(this.right-this.left)/this.view.fullWidth/this.zoom,g=(this.top-this.bottom)/this.view.fullHeight/this.zoom;l+=p*this.view.offsetX,u=l+p*this.view.width,d-=g*this.view.offsetY,h=d-g*this.view.height}this.projectionMatrix.makeOrthographic(l,u,d,h,this.near,this.far,this.coordinateSystem),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const t=super.toJSON(e);return t.object.zoom=this.zoom,t.object.left=this.left,t.object.right=this.right,t.object.top=this.top,t.object.bottom=this.bottom,t.object.near=this.near,t.object.far=this.far,this.view!==null&&(t.object.view=Object.assign({},this.view)),t}}class Yy extends Xy{constructor(){super(new lg(-5,5,5,-5,.5,500)),this.isDirectionalLightShadow=!0}}class jm extends ag{constructor(e,t){super(e,t),this.isDirectionalLight=!0,this.type="DirectionalLight",this.position.copy(un.DEFAULT_UP),this.updateMatrix(),this.target=new un,this.shadow=new Yy}dispose(){this.shadow.dispose()}copy(e){return super.copy(e),this.target=e.target.clone(),this.shadow=e.shadow.clone(),this}}class $y extends ag{constructor(e,t){super(e,t),this.isAmbientLight=!0,this.type="AmbientLight"}}class qy extends ti{constructor(e=[]){super(),this.isArrayCamera=!0,this.cameras=e}}class Ky{constructor(e=!0){this.autoStart=e,this.startTime=0,this.oldTime=0,this.elapsedTime=0,this.running=!1}start(){this.startTime=Wm(),this.oldTime=this.startTime,this.elapsedTime=0,this.running=!0}stop(){this.getElapsedTime(),this.running=!1,this.autoStart=!1}getElapsedTime(){return this.getDelta(),this.elapsedTime}getDelta(){let e=0;if(this.autoStart&&!this.running)return this.start(),0;if(this.running){const t=Wm();e=(t-this.oldTime)/1e3,this.oldTime=t,this.elapsedTime+=e}return e}}function Wm(){return performance.now()}class Zy extends Ql{constructor(e=10,t=10,r=4473924,a=8947848){r=new yt(r),a=new yt(a);const l=t/2,u=e/t,d=e/2,h=[],p=[];for(let _=0,S=0,E=-d;_<=t;_++,E+=u){h.push(-d,0,E,d,0,E),h.push(E,0,-d,E,0,d);const w=_===l?r:a;w.toArray(p,S),S+=3,w.toArray(p,S),S+=3,w.toArray(p,S),S+=3,w.toArray(p,S),S+=3}const g=new Yt;g.setAttribute("position",new Ft(h,3)),g.setAttribute("color",new Ft(p,3));const x=new ni({vertexColors:!0,toneMapped:!1});super(g,x),this.type="GridHelper"}dispose(){this.geometry.dispose(),this.material.dispose()}}const Xm=new K;let Fl,md;class Jy extends un{constructor(e=new K(0,0,1),t=new K(0,0,0),r=1,a=16776960,l=r*.2,u=l*.2){super(),this.type="ArrowHelper",Fl===void 0&&(Fl=new Yt,Fl.setAttribute("position",new Ft([0,0,0,0,1,0],3)),md=new qi(0,.5,1,5,1),md.translate(0,-.5,0)),this.position.copy(t),this.line=new Tr(Fl,new ni({color:a,toneMapped:!1})),this.line.matrixAutoUpdate=!1,this.add(this.line),this.cone=new Tt(md,new En({color:a,toneMapped:!1})),this.cone.matrixAutoUpdate=!1,this.add(this.cone),this.setDirection(e),this.setLength(r,l,u)}setDirection(e){if(e.y>.99999)this.quaternion.set(0,0,0,1);else if(e.y<-.99999)this.quaternion.set(1,0,0,0);else{Xm.set(e.z,0,-e.x).normalize();const t=Math.acos(e.y);this.quaternion.setFromAxisAngle(Xm,t)}}setLength(e,t=e*.2,r=t*.2){this.line.scale.set(1,Math.max(1e-4,e-t),1),this.line.updateMatrix(),this.cone.scale.set(r,t,r),this.cone.position.y=e,this.cone.updateMatrix()}setColor(e){this.line.material.color.set(e),this.cone.material.color.set(e)}copy(e){return super.copy(e,!1),this.line.copy(e.line),this.cone.copy(e.cone),this}dispose(){this.line.geometry.dispose(),this.line.material.dispose(),this.cone.geometry.dispose(),this.cone.material.dispose()}}function Ym(s,e,t,r){const a=Qy(r);switch(t){case F0:return s*e;case O0:return s*e;case z0:return s*e*2;case B0:return s*e/a.components*a.byteLength;case xf:return s*e/a.components*a.byteLength;case H0:return s*e*2/a.components*a.byteLength;case _f:return s*e*2/a.components*a.byteLength;case k0:return s*e*3/a.components*a.byteLength;case pi:return s*e*4/a.components*a.byteLength;case yf:return s*e*4/a.components*a.byteLength;case Vl:case Gl:return Math.floor((s+3)/4)*Math.floor((e+3)/4)*8;case jl:case Wl:return Math.floor((s+3)/4)*Math.floor((e+3)/4)*16;case Od:case Bd:return Math.max(s,16)*Math.max(e,8)/4;case kd:case zd:return Math.max(s,8)*Math.max(e,8)/2;case Hd:case Vd:return Math.floor((s+3)/4)*Math.floor((e+3)/4)*8;case Gd:return Math.floor((s+3)/4)*Math.floor((e+3)/4)*16;case jd:return Math.floor((s+3)/4)*Math.floor((e+3)/4)*16;case Wd:return Math.floor((s+4)/5)*Math.floor((e+3)/4)*16;case Xd:return Math.floor((s+4)/5)*Math.floor((e+4)/5)*16;case Yd:return Math.floor((s+5)/6)*Math.floor((e+4)/5)*16;case $d:return Math.floor((s+5)/6)*Math.floor((e+5)/6)*16;case qd:return Math.floor((s+7)/8)*Math.floor((e+4)/5)*16;case Kd:return Math.floor((s+7)/8)*Math.floor((e+5)/6)*16;case Zd:return Math.floor((s+7)/8)*Math.floor((e+7)/8)*16;case Jd:return Math.floor((s+9)/10)*Math.floor((e+4)/5)*16;case Qd:return Math.floor((s+9)/10)*Math.floor((e+5)/6)*16;case ef:return Math.floor((s+9)/10)*Math.floor((e+7)/8)*16;case tf:return Math.floor((s+9)/10)*Math.floor((e+9)/10)*16;case nf:return Math.floor((s+11)/12)*Math.floor((e+9)/10)*16;case rf:return Math.floor((s+11)/12)*Math.floor((e+11)/12)*16;case Xl:case sf:case of:return Math.ceil(s/4)*Math.ceil(e/4)*16;case V0:case af:return Math.ceil(s/4)*Math.ceil(e/4)*8;case lf:case cf:return Math.ceil(s/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${t} format.`)}function Qy(s){switch(s){case Ki:case D0:return{byteLength:1,components:1};case ea:case I0:case na:return{byteLength:2,components:1};case gf:case vf:return{byteLength:2,components:4};case os:case mf:case Wi:return{byteLength:4,components:1};case U0:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${s}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:pf}}));typeof window<"u"&&(window.__THREE__?console.warn("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=pf);/**
 * @license
 * Copyright 2010-2024 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function cg(){let s=null,e=!1,t=null,r=null;function a(l,u){t(l,u),r=s.requestAnimationFrame(a)}return{start:function(){e!==!0&&t!==null&&(r=s.requestAnimationFrame(a),e=!0)},stop:function(){s.cancelAnimationFrame(r),e=!1},setAnimationLoop:function(l){t=l},setContext:function(l){s=l}}}function e1(s){const e=new WeakMap;function t(d,h){const p=d.array,g=d.usage,x=p.byteLength,_=s.createBuffer();s.bindBuffer(h,_),s.bufferData(h,p,g),d.onUploadCallback();let S;if(p instanceof Float32Array)S=s.FLOAT;else if(p instanceof Uint16Array)d.isFloat16BufferAttribute?S=s.HALF_FLOAT:S=s.UNSIGNED_SHORT;else if(p instanceof Int16Array)S=s.SHORT;else if(p instanceof Uint32Array)S=s.UNSIGNED_INT;else if(p instanceof Int32Array)S=s.INT;else if(p instanceof Int8Array)S=s.BYTE;else if(p instanceof Uint8Array)S=s.UNSIGNED_BYTE;else if(p instanceof Uint8ClampedArray)S=s.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+p);return{buffer:_,type:S,bytesPerElement:p.BYTES_PER_ELEMENT,version:d.version,size:x}}function r(d,h,p){const g=h.array,x=h.updateRanges;if(s.bindBuffer(p,d),x.length===0)s.bufferSubData(p,0,g);else{x.sort((S,E)=>S.start-E.start);let _=0;for(let S=1;S<x.length;S++){const E=x[_],w=x[S];w.start<=E.start+E.count+1?E.count=Math.max(E.count,w.start+w.count-E.start):(++_,x[_]=w)}x.length=_+1;for(let S=0,E=x.length;S<E;S++){const w=x[S];s.bufferSubData(p,w.start*g.BYTES_PER_ELEMENT,g,w.start,w.count)}h.clearUpdateRanges()}h.onUploadCallback()}function a(d){return d.isInterleavedBufferAttribute&&(d=d.data),e.get(d)}function l(d){d.isInterleavedBufferAttribute&&(d=d.data);const h=e.get(d);h&&(s.deleteBuffer(h.buffer),e.delete(d))}function u(d,h){if(d.isInterleavedBufferAttribute&&(d=d.data),d.isGLBufferAttribute){const g=e.get(d);(!g||g.version<d.version)&&e.set(d,{buffer:d.buffer,type:d.type,bytesPerElement:d.elementSize,version:d.version});return}const p=e.get(d);if(p===void 0)e.set(d,t(d,h));else if(p.version<d.version){if(p.size!==d.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");r(p.buffer,d,h),p.version=d.version}}return{get:a,remove:l,update:u}}var t1=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,n1=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,i1=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,r1=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,s1=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,o1=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,a1=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,l1=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,c1=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec3 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 ).rgb;
	}
#endif`,u1=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,d1=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,f1=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,h1=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,p1=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,m1=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,g1=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,v1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,x1=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,_1=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,y1=`#if defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#elif defined( USE_COLOR )
	diffuseColor.rgb *= vColor;
#endif`,S1=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR )
	varying vec3 vColor;
#endif`,M1=`#if defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec3 vColor;
#endif`,E1=`#if defined( USE_COLOR_ALPHA )
	vColor = vec4( 1.0 );
#elif defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec3( 1.0 );
#endif
#ifdef USE_COLOR
	vColor *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.xyz *= instanceColor.xyz;
#endif
#ifdef USE_BATCHING_COLOR
	vec3 batchingColor = getBatchingColor( getIndirectIndex( gl_DrawID ) );
	vColor.xyz *= batchingColor.xyz;
#endif`,w1=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
mat3 transposeMat3( const in mat3 m ) {
	mat3 tmp;
	tmp[ 0 ] = vec3( m[ 0 ].x, m[ 1 ].x, m[ 2 ].x );
	tmp[ 1 ] = vec3( m[ 0 ].y, m[ 1 ].y, m[ 2 ].y );
	tmp[ 2 ] = vec3( m[ 0 ].z, m[ 1 ].z, m[ 2 ].z );
	return tmp;
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,T1=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,b1=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,A1=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,C1=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,R1=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,P1=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,N1="gl_FragColor = linearToOutputTexel( gl_FragColor );",L1=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,D1=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * vec3( flipEnvMap * reflectVec.x, reflectVec.yz ) );
	#else
		vec4 envColor = vec4( 0.0 );
	#endif
	#ifdef ENVMAP_BLENDING_MULTIPLY
		outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_MIX )
		outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
	#elif defined( ENVMAP_BLENDING_ADD )
		outgoingLight += envColor.xyz * specularStrength * reflectivity;
	#endif
#endif`,I1=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform float flipEnvMap;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
	
#endif`,U1=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,F1=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,k1=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,O1=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,z1=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,B1=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,H1=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,V1=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,G1=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,j1=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,W1=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,X1=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif`,Y1=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, roughness * roughness) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,$1=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,q1=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,K1=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,Z1=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,J1=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb * ( 1.0 - metalnessFactor );
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = mix( min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = mix( vec3( 0.04 ), diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.07, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,Q1=`struct PhysicalMaterial {
	vec3 diffuseColor;
	float roughness;
	vec3 specularColor;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		float v = 0.5 / ( gv + gl );
		return saturate(v);
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColor;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transposeMat3( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float a = roughness < 0.25 ? -339.2 * r2 + 161.4 * roughness - 25.9 : -8.48 * r2 + 14.3 * roughness - 9.95;
	float b = roughness < 0.25 ? 44.0 * r2 - 23.7 * roughness + 3.26 : 1.97 * r2 - 3.27 * roughness + 0.72;
	float DG = exp( a * dotNV + b ) + ( roughness < 0.25 ? 0.0 : 0.1 * ( roughness - 0.25 ) );
	return saturate( DG * RECIPROCAL_PI );
}
vec2 DFGApprox( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	const vec4 c0 = vec4( - 1, - 0.0275, - 0.572, 0.022 );
	const vec4 c1 = vec4( 1, 0.0425, 1.04, - 0.04 );
	vec4 r = roughness * c0 + c1;
	float a004 = min( r.x * r.x, exp2( - 9.28 * dotNV ) ) * r.x + r.y;
	vec2 fab = vec2( - 1.04, 1.04 ) * a004 + r.zw;
	return fab;
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	vec2 fab = DFGApprox( normal, viewDir, roughness );
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColor * t2.x + ( vec3( 1.0 ) - material.specularColor ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseColor * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
	#endif
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnel, material.roughness, singleScattering, multiScattering );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScattering, multiScattering );
	#endif
	vec3 totalScattering = singleScattering + multiScattering;
	vec3 diffuse = material.diffuseColor * ( 1.0 - max( max( totalScattering.r, totalScattering.g ), totalScattering.b ) );
	reflectedLight.indirectSpecular += radiance * singleScattering;
	reflectedLight.indirectSpecular += multiScattering * cosineWeightedIrradiance;
	reflectedLight.indirectDiffuse += diffuse * cosineWeightedIrradiance;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,eS=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnel = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,tS=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD ) && defined( ENVMAP_TYPE_CUBE_UV )
		iblIrradiance += getIBLIrradiance( geometryNormal );
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,nS=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,iS=`#if defined( USE_LOGDEPTHBUF )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,rS=`#if defined( USE_LOGDEPTHBUF )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,sS=`#ifdef USE_LOGDEPTHBUF
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,oS=`#ifdef USE_LOGDEPTHBUF
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,aS=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,lS=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,cS=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,uS=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,dS=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,fS=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,hS=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,pS=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,mS=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,gS=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,vS=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,xS=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,_S=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,yS=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,SS=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,MS=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,ES=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,wS=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,TS=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,bS=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,AS=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,CS=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,RS=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return depth * ( near - far ) - near;
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	return ( near * far ) / ( ( far - near ) * depth - far );
}`,PS=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,NS=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,LS=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,DS=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,IS=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,US=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,FS=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform sampler2D pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	float texture2DCompare( sampler2D depths, vec2 uv, float compare ) {
		return step( compare, unpackRGBAToDepth( texture2D( depths, uv ) ) );
	}
	vec2 texture2DDistribution( sampler2D shadow, vec2 uv ) {
		return unpackRGBATo2Half( texture2D( shadow, uv ) );
	}
	float VSMShadow (sampler2D shadow, vec2 uv, float compare ){
		float occlusion = 1.0;
		vec2 distribution = texture2DDistribution( shadow, uv );
		float hard_shadow = step( compare , distribution.x );
		if (hard_shadow != 1.0 ) {
			float distance = compare - distribution.x ;
			float variance = max( 0.00000, distribution.y * distribution.y );
			float softness_probability = variance / (variance + distance * distance );			softness_probability = clamp( ( softness_probability - 0.3 ) / ( 0.95 - 0.3 ), 0.0, 1.0 );			occlusion = clamp( max( hard_shadow, softness_probability ), 0.0, 1.0 );
		}
		return occlusion;
	}
	float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
		float shadow = 1.0;
		shadowCoord.xyz /= shadowCoord.w;
		shadowCoord.z += shadowBias;
		bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
		bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
		if ( frustumTest ) {
		#if defined( SHADOWMAP_TYPE_PCF )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx0 = - texelSize.x * shadowRadius;
			float dy0 = - texelSize.y * shadowRadius;
			float dx1 = + texelSize.x * shadowRadius;
			float dy1 = + texelSize.y * shadowRadius;
			float dx2 = dx0 / 2.0;
			float dy2 = dy0 / 2.0;
			float dx3 = dx1 / 2.0;
			float dy3 = dy1 / 2.0;
			shadow = (
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy2 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx2, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx3, dy3 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( 0.0, dy1 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, shadowCoord.xy + vec2( dx1, dy1 ), shadowCoord.z )
			) * ( 1.0 / 17.0 );
		#elif defined( SHADOWMAP_TYPE_PCF_SOFT )
			vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
			float dx = texelSize.x;
			float dy = texelSize.y;
			vec2 uv = shadowCoord.xy;
			vec2 f = fract( uv * shadowMapSize + 0.5 );
			uv -= f * texelSize;
			shadow = (
				texture2DCompare( shadowMap, uv, shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( dx, 0.0 ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + vec2( 0.0, dy ), shadowCoord.z ) +
				texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, 0.0 ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 0.0 ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( -dx, dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, dy ), shadowCoord.z ),
					 f.x ) +
				mix( texture2DCompare( shadowMap, uv + vec2( 0.0, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( 0.0, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( texture2DCompare( shadowMap, uv + vec2( dx, -dy ), shadowCoord.z ),
					 texture2DCompare( shadowMap, uv + vec2( dx, 2.0 * dy ), shadowCoord.z ),
					 f.y ) +
				mix( mix( texture2DCompare( shadowMap, uv + vec2( -dx, -dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, -dy ), shadowCoord.z ),
						  f.x ),
					 mix( texture2DCompare( shadowMap, uv + vec2( -dx, 2.0 * dy ), shadowCoord.z ),
						  texture2DCompare( shadowMap, uv + vec2( 2.0 * dx, 2.0 * dy ), shadowCoord.z ),
						  f.x ),
					 f.y )
			) * ( 1.0 / 9.0 );
		#elif defined( SHADOWMAP_TYPE_VSM )
			shadow = VSMShadow( shadowMap, shadowCoord.xy, shadowCoord.z );
		#else
			shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );
		#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	vec2 cubeToUV( vec3 v, float texelSizeY ) {
		vec3 absV = abs( v );
		float scaleToCube = 1.0 / max( absV.x, max( absV.y, absV.z ) );
		absV *= scaleToCube;
		v *= scaleToCube * ( 1.0 - 2.0 * texelSizeY );
		vec2 planar = v.xy;
		float almostATexel = 1.5 * texelSizeY;
		float almostOne = 1.0 - almostATexel;
		if ( absV.z >= almostOne ) {
			if ( v.z > 0.0 )
				planar.x = 4.0 - v.x;
		} else if ( absV.x >= almostOne ) {
			float signX = sign( v.x );
			planar.x = v.z * signX + 2.0 * signX;
		} else if ( absV.y >= almostOne ) {
			float signY = sign( v.y );
			planar.x = v.x + 2.0 * signY + 2.0;
			planar.y = v.z * signY - 2.0;
		}
		return vec2( 0.125, 0.25 ) * planar + vec2( 0.375, 0.75 );
	}
	float getPointShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		
		float lightToPositionLength = length( lightToPosition );
		if ( lightToPositionLength - shadowCameraFar <= 0.0 && lightToPositionLength - shadowCameraNear >= 0.0 ) {
			float dp = ( lightToPositionLength - shadowCameraNear ) / ( shadowCameraFar - shadowCameraNear );			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			vec2 texelSize = vec2( 1.0 ) / ( shadowMapSize * vec2( 4.0, 2.0 ) );
			#if defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_PCF_SOFT ) || defined( SHADOWMAP_TYPE_VSM )
				vec2 offset = vec2( - 1, 1 ) * shadowRadius * texelSize.y;
				shadow = (
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yyx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxy, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.xxx, texelSize.y ), dp ) +
					texture2DCompare( shadowMap, cubeToUV( bd3D + offset.yxx, texelSize.y ), dp )
				) * ( 1.0 / 9.0 );
			#else
				shadow = texture2DCompare( shadowMap, cubeToUV( bd3D, texelSize.y ), dp );
			#endif
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
#endif`,kS=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,OS=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,zS=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,BS=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,HS=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,VS=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,GS=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,jS=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,WS=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,XS=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,YS=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,$S=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseColor, material.specularColor, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,qS=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
		
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
		
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		
		#else
		
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,KS=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,ZS=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,JS=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,QS=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const eM=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,tM=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,nM=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,iM=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float flipEnvMap;
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vec3( flipEnvMap * vWorldDirection.x, vWorldDirection.yz ) );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,rM=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,sM=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,oM=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,aM=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	float fragCoordZ = 0.5 * vHighPrecisionZW[0] / vHighPrecisionZW[1] + 0.5;
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,lM=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,cM=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = packDepthToRGBA( dist );
}`,uM=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,dM=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,fM=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,hM=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,pM=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,mM=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,gM=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,vM=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,xM=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,_M=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,yM=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,SM=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <packing>
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( packNormalToRGB( normal ), diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,MM=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,EM=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,wM=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,TM=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
		float sheenEnergyComp = 1.0 - 0.157 * max3( material.sheenColor );
		outgoingLight = outgoingLight * sheenEnergyComp + sheenSpecularDirect + sheenSpecularIndirect;
	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,bM=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,AM=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,CM=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,RM=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,PM=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,NM=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <packing>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,LM=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,DM=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,mt={alphahash_fragment:t1,alphahash_pars_fragment:n1,alphamap_fragment:i1,alphamap_pars_fragment:r1,alphatest_fragment:s1,alphatest_pars_fragment:o1,aomap_fragment:a1,aomap_pars_fragment:l1,batching_pars_vertex:c1,batching_vertex:u1,begin_vertex:d1,beginnormal_vertex:f1,bsdfs:h1,iridescence_fragment:p1,bumpmap_pars_fragment:m1,clipping_planes_fragment:g1,clipping_planes_pars_fragment:v1,clipping_planes_pars_vertex:x1,clipping_planes_vertex:_1,color_fragment:y1,color_pars_fragment:S1,color_pars_vertex:M1,color_vertex:E1,common:w1,cube_uv_reflection_fragment:T1,defaultnormal_vertex:b1,displacementmap_pars_vertex:A1,displacementmap_vertex:C1,emissivemap_fragment:R1,emissivemap_pars_fragment:P1,colorspace_fragment:N1,colorspace_pars_fragment:L1,envmap_fragment:D1,envmap_common_pars_fragment:I1,envmap_pars_fragment:U1,envmap_pars_vertex:F1,envmap_physical_pars_fragment:Y1,envmap_vertex:k1,fog_vertex:O1,fog_pars_vertex:z1,fog_fragment:B1,fog_pars_fragment:H1,gradientmap_pars_fragment:V1,lightmap_pars_fragment:G1,lights_lambert_fragment:j1,lights_lambert_pars_fragment:W1,lights_pars_begin:X1,lights_toon_fragment:$1,lights_toon_pars_fragment:q1,lights_phong_fragment:K1,lights_phong_pars_fragment:Z1,lights_physical_fragment:J1,lights_physical_pars_fragment:Q1,lights_fragment_begin:eS,lights_fragment_maps:tS,lights_fragment_end:nS,logdepthbuf_fragment:iS,logdepthbuf_pars_fragment:rS,logdepthbuf_pars_vertex:sS,logdepthbuf_vertex:oS,map_fragment:aS,map_pars_fragment:lS,map_particle_fragment:cS,map_particle_pars_fragment:uS,metalnessmap_fragment:dS,metalnessmap_pars_fragment:fS,morphinstance_vertex:hS,morphcolor_vertex:pS,morphnormal_vertex:mS,morphtarget_pars_vertex:gS,morphtarget_vertex:vS,normal_fragment_begin:xS,normal_fragment_maps:_S,normal_pars_fragment:yS,normal_pars_vertex:SS,normal_vertex:MS,normalmap_pars_fragment:ES,clearcoat_normal_fragment_begin:wS,clearcoat_normal_fragment_maps:TS,clearcoat_pars_fragment:bS,iridescence_pars_fragment:AS,opaque_fragment:CS,packing:RS,premultiplied_alpha_fragment:PS,project_vertex:NS,dithering_fragment:LS,dithering_pars_fragment:DS,roughnessmap_fragment:IS,roughnessmap_pars_fragment:US,shadowmap_pars_fragment:FS,shadowmap_pars_vertex:kS,shadowmap_vertex:OS,shadowmask_pars_fragment:zS,skinbase_vertex:BS,skinning_pars_vertex:HS,skinning_vertex:VS,skinnormal_vertex:GS,specularmap_fragment:jS,specularmap_pars_fragment:WS,tonemapping_fragment:XS,tonemapping_pars_fragment:YS,transmission_fragment:$S,transmission_pars_fragment:qS,uv_pars_fragment:KS,uv_pars_vertex:ZS,uv_vertex:JS,worldpos_vertex:QS,background_vert:eM,background_frag:tM,backgroundCube_vert:nM,backgroundCube_frag:iM,cube_vert:rM,cube_frag:sM,depth_vert:oM,depth_frag:aM,distanceRGBA_vert:lM,distanceRGBA_frag:cM,equirect_vert:uM,equirect_frag:dM,linedashed_vert:fM,linedashed_frag:hM,meshbasic_vert:pM,meshbasic_frag:mM,meshlambert_vert:gM,meshlambert_frag:vM,meshmatcap_vert:xM,meshmatcap_frag:_M,meshnormal_vert:yM,meshnormal_frag:SM,meshphong_vert:MM,meshphong_frag:EM,meshphysical_vert:wM,meshphysical_frag:TM,meshtoon_vert:bM,meshtoon_frag:AM,points_vert:CM,points_frag:RM,shadow_vert:PM,shadow_frag:NM,sprite_vert:LM,sprite_frag:DM},Ue={common:{diffuse:{value:new yt(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new ht},alphaMap:{value:null},alphaMapTransform:{value:new ht},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new ht}},envmap:{envMap:{value:null},envMapRotation:{value:new ht},flipEnvMap:{value:-1},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new ht}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new ht}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new ht},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new ht},normalScale:{value:new Ke(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new ht},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new ht}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new ht}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new ht}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new yt(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMap:{value:[]},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotShadowMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMap:{value:[]},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null}},points:{diffuse:{value:new yt(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new ht},alphaTest:{value:0},uvTransform:{value:new ht}},sprite:{diffuse:{value:new yt(16777215)},opacity:{value:1},center:{value:new Ke(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new ht},alphaMap:{value:null},alphaMapTransform:{value:new ht},alphaTest:{value:0}}},Mi={basic:{uniforms:Pn([Ue.common,Ue.specularmap,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.fog]),vertexShader:mt.meshbasic_vert,fragmentShader:mt.meshbasic_frag},lambert:{uniforms:Pn([Ue.common,Ue.specularmap,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.fog,Ue.lights,{emissive:{value:new yt(0)}}]),vertexShader:mt.meshlambert_vert,fragmentShader:mt.meshlambert_frag},phong:{uniforms:Pn([Ue.common,Ue.specularmap,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.fog,Ue.lights,{emissive:{value:new yt(0)},specular:{value:new yt(1118481)},shininess:{value:30}}]),vertexShader:mt.meshphong_vert,fragmentShader:mt.meshphong_frag},standard:{uniforms:Pn([Ue.common,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.roughnessmap,Ue.metalnessmap,Ue.fog,Ue.lights,{emissive:{value:new yt(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:mt.meshphysical_vert,fragmentShader:mt.meshphysical_frag},toon:{uniforms:Pn([Ue.common,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.gradientmap,Ue.fog,Ue.lights,{emissive:{value:new yt(0)}}]),vertexShader:mt.meshtoon_vert,fragmentShader:mt.meshtoon_frag},matcap:{uniforms:Pn([Ue.common,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.fog,{matcap:{value:null}}]),vertexShader:mt.meshmatcap_vert,fragmentShader:mt.meshmatcap_frag},points:{uniforms:Pn([Ue.points,Ue.fog]),vertexShader:mt.points_vert,fragmentShader:mt.points_frag},dashed:{uniforms:Pn([Ue.common,Ue.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:mt.linedashed_vert,fragmentShader:mt.linedashed_frag},depth:{uniforms:Pn([Ue.common,Ue.displacementmap]),vertexShader:mt.depth_vert,fragmentShader:mt.depth_frag},normal:{uniforms:Pn([Ue.common,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,{opacity:{value:1}}]),vertexShader:mt.meshnormal_vert,fragmentShader:mt.meshnormal_frag},sprite:{uniforms:Pn([Ue.sprite,Ue.fog]),vertexShader:mt.sprite_vert,fragmentShader:mt.sprite_frag},background:{uniforms:{uvTransform:{value:new ht},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:mt.background_vert,fragmentShader:mt.background_frag},backgroundCube:{uniforms:{envMap:{value:null},flipEnvMap:{value:-1},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new ht}},vertexShader:mt.backgroundCube_vert,fragmentShader:mt.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:mt.cube_vert,fragmentShader:mt.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:mt.equirect_vert,fragmentShader:mt.equirect_frag},distanceRGBA:{uniforms:Pn([Ue.common,Ue.displacementmap,{referencePosition:{value:new K},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:mt.distanceRGBA_vert,fragmentShader:mt.distanceRGBA_frag},shadow:{uniforms:Pn([Ue.lights,Ue.fog,{color:{value:new yt(0)},opacity:{value:1}}]),vertexShader:mt.shadow_vert,fragmentShader:mt.shadow_frag}};Mi.physical={uniforms:Pn([Mi.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new ht},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new ht},clearcoatNormalScale:{value:new Ke(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new ht},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new ht},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new ht},sheen:{value:0},sheenColor:{value:new yt(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new ht},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new ht},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new ht},transmissionSamplerSize:{value:new Ke},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new ht},attenuationDistance:{value:0},attenuationColor:{value:new yt(0)},specularColor:{value:new yt(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new ht},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new ht},anisotropyVector:{value:new Ke},anisotropyMap:{value:null},anisotropyMapTransform:{value:new ht}}]),vertexShader:mt.meshphysical_vert,fragmentShader:mt.meshphysical_frag};const kl={r:0,b:0,g:0},Jr=new Ti,IM=new Vt;function UM(s,e,t,r,a,l,u){const d=new yt(0);let h=l===!0?0:1,p,g,x=null,_=0,S=null;function E(D){let R=D.isScene===!0?D.background:null;return R&&R.isTexture&&(R=(D.backgroundBlurriness>0?t:e).get(R)),R}function w(D){let R=!1;const F=E(D);F===null?v(d,h):F&&F.isColor&&(v(F,1),R=!0);const I=s.xr.getEnvironmentBlendMode();I==="additive"?r.buffers.color.setClear(0,0,0,1,u):I==="alpha-blend"&&r.buffers.color.setClear(0,0,0,0,u),(s.autoClear||R)&&(r.buffers.depth.setTest(!0),r.buffers.depth.setMask(!0),r.buffers.color.setMask(!0),s.clear(s.autoClearColor,s.autoClearDepth,s.autoClearStencil))}function y(D,R){const F=E(R);F&&(F.isCubeTexture||F.mapping===nc)?(g===void 0&&(g=new Tt(new mi(1,1,1),new Pr({name:"BackgroundCubeMaterial",uniforms:oo(Mi.backgroundCube.uniforms),vertexShader:Mi.backgroundCube.vertexShader,fragmentShader:Mi.backgroundCube.fragmentShader,side:On,depthTest:!1,depthWrite:!1,fog:!1})),g.geometry.deleteAttribute("normal"),g.geometry.deleteAttribute("uv"),g.onBeforeRender=function(I,k,j){this.matrixWorld.copyPosition(j.matrixWorld)},Object.defineProperty(g.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),a.update(g)),Jr.copy(R.backgroundRotation),Jr.x*=-1,Jr.y*=-1,Jr.z*=-1,F.isCubeTexture&&F.isRenderTargetTexture===!1&&(Jr.y*=-1,Jr.z*=-1),g.material.uniforms.envMap.value=F,g.material.uniforms.flipEnvMap.value=F.isCubeTexture&&F.isRenderTargetTexture===!1?-1:1,g.material.uniforms.backgroundBlurriness.value=R.backgroundBlurriness,g.material.uniforms.backgroundIntensity.value=R.backgroundIntensity,g.material.uniforms.backgroundRotation.value.setFromMatrix4(IM.makeRotationFromEuler(Jr)),g.material.toneMapped=Pt.getTransfer(F.colorSpace)!==It,(x!==F||_!==F.version||S!==s.toneMapping)&&(g.material.needsUpdate=!0,x=F,_=F.version,S=s.toneMapping),g.layers.enableAll(),D.unshift(g,g.geometry,g.material,0,0,null)):F&&F.isTexture&&(p===void 0&&(p=new Tt(new Nr(2,2),new Pr({name:"BackgroundMaterial",uniforms:oo(Mi.background.uniforms),vertexShader:Mi.background.vertexShader,fragmentShader:Mi.background.fragmentShader,side:Rr,depthTest:!1,depthWrite:!1,fog:!1})),p.geometry.deleteAttribute("normal"),Object.defineProperty(p.material,"map",{get:function(){return this.uniforms.t2D.value}}),a.update(p)),p.material.uniforms.t2D.value=F,p.material.uniforms.backgroundIntensity.value=R.backgroundIntensity,p.material.toneMapped=Pt.getTransfer(F.colorSpace)!==It,F.matrixAutoUpdate===!0&&F.updateMatrix(),p.material.uniforms.uvTransform.value.copy(F.matrix),(x!==F||_!==F.version||S!==s.toneMapping)&&(p.material.needsUpdate=!0,x=F,_=F.version,S=s.toneMapping),p.layers.enableAll(),D.unshift(p,p.geometry,p.material,0,0,null))}function v(D,R){D.getRGB(kl,Q0(s)),r.buffers.color.setClear(kl.r,kl.g,kl.b,R,u)}function P(){g!==void 0&&(g.geometry.dispose(),g.material.dispose()),p!==void 0&&(p.geometry.dispose(),p.material.dispose())}return{getClearColor:function(){return d},setClearColor:function(D,R=1){d.set(D),h=R,v(d,h)},getClearAlpha:function(){return h},setClearAlpha:function(D){h=D,v(d,h)},render:w,addToRenderList:y,dispose:P}}function FM(s,e){const t=s.getParameter(s.MAX_VERTEX_ATTRIBS),r={},a=_(null);let l=a,u=!1;function d(A,V,B,Y,ee){let ce=!1;const W=x(Y,B,V);l!==W&&(l=W,p(l.object)),ce=S(A,Y,B,ee),ce&&E(A,Y,B,ee),ee!==null&&e.update(ee,s.ELEMENT_ARRAY_BUFFER),(ce||u)&&(u=!1,R(A,V,B,Y),ee!==null&&s.bindBuffer(s.ELEMENT_ARRAY_BUFFER,e.get(ee).buffer))}function h(){return s.createVertexArray()}function p(A){return s.bindVertexArray(A)}function g(A){return s.deleteVertexArray(A)}function x(A,V,B){const Y=B.wireframe===!0;let ee=r[A.id];ee===void 0&&(ee={},r[A.id]=ee);let ce=ee[V.id];ce===void 0&&(ce={},ee[V.id]=ce);let W=ce[Y];return W===void 0&&(W=_(h()),ce[Y]=W),W}function _(A){const V=[],B=[],Y=[];for(let ee=0;ee<t;ee++)V[ee]=0,B[ee]=0,Y[ee]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:V,enabledAttributes:B,attributeDivisors:Y,object:A,attributes:{},index:null}}function S(A,V,B,Y){const ee=l.attributes,ce=V.attributes;let W=0;const J=B.getAttributes();for(const O in J)if(J[O].location>=0){const se=ee[O];let z=ce[O];if(z===void 0&&(O==="instanceMatrix"&&A.instanceMatrix&&(z=A.instanceMatrix),O==="instanceColor"&&A.instanceColor&&(z=A.instanceColor)),se===void 0||se.attribute!==z||z&&se.data!==z.data)return!0;W++}return l.attributesNum!==W||l.index!==Y}function E(A,V,B,Y){const ee={},ce=V.attributes;let W=0;const J=B.getAttributes();for(const O in J)if(J[O].location>=0){let se=ce[O];se===void 0&&(O==="instanceMatrix"&&A.instanceMatrix&&(se=A.instanceMatrix),O==="instanceColor"&&A.instanceColor&&(se=A.instanceColor));const z={};z.attribute=se,se&&se.data&&(z.data=se.data),ee[O]=z,W++}l.attributes=ee,l.attributesNum=W,l.index=Y}function w(){const A=l.newAttributes;for(let V=0,B=A.length;V<B;V++)A[V]=0}function y(A){v(A,0)}function v(A,V){const B=l.newAttributes,Y=l.enabledAttributes,ee=l.attributeDivisors;B[A]=1,Y[A]===0&&(s.enableVertexAttribArray(A),Y[A]=1),ee[A]!==V&&(s.vertexAttribDivisor(A,V),ee[A]=V)}function P(){const A=l.newAttributes,V=l.enabledAttributes;for(let B=0,Y=V.length;B<Y;B++)V[B]!==A[B]&&(s.disableVertexAttribArray(B),V[B]=0)}function D(A,V,B,Y,ee,ce,W){W===!0?s.vertexAttribIPointer(A,V,B,ee,ce):s.vertexAttribPointer(A,V,B,Y,ee,ce)}function R(A,V,B,Y){w();const ee=Y.attributes,ce=B.getAttributes(),W=V.defaultAttributeValues;for(const J in ce){const O=ce[J];if(O.location>=0){let ae=ee[J];if(ae===void 0&&(J==="instanceMatrix"&&A.instanceMatrix&&(ae=A.instanceMatrix),J==="instanceColor"&&A.instanceColor&&(ae=A.instanceColor)),ae!==void 0){const se=ae.normalized,z=ae.itemSize,oe=e.get(ae);if(oe===void 0)continue;const Ne=oe.buffer,ne=oe.type,fe=oe.bytesPerElement,Me=ne===s.INT||ne===s.UNSIGNED_INT||ae.gpuType===mf;if(ae.isInterleavedBufferAttribute){const xe=ae.data,Re=xe.stride,Oe=ae.offset;if(xe.isInstancedInterleavedBuffer){for(let et=0;et<O.locationSize;et++)v(O.location+et,xe.meshPerAttribute);A.isInstancedMesh!==!0&&Y._maxInstanceCount===void 0&&(Y._maxInstanceCount=xe.meshPerAttribute*xe.count)}else for(let et=0;et<O.locationSize;et++)y(O.location+et);s.bindBuffer(s.ARRAY_BUFFER,Ne);for(let et=0;et<O.locationSize;et++)D(O.location+et,z/O.locationSize,ne,se,Re*fe,(Oe+z/O.locationSize*et)*fe,Me)}else{if(ae.isInstancedBufferAttribute){for(let xe=0;xe<O.locationSize;xe++)v(O.location+xe,ae.meshPerAttribute);A.isInstancedMesh!==!0&&Y._maxInstanceCount===void 0&&(Y._maxInstanceCount=ae.meshPerAttribute*ae.count)}else for(let xe=0;xe<O.locationSize;xe++)y(O.location+xe);s.bindBuffer(s.ARRAY_BUFFER,Ne);for(let xe=0;xe<O.locationSize;xe++)D(O.location+xe,z/O.locationSize,ne,se,z*fe,z/O.locationSize*xe*fe,Me)}}else if(W!==void 0){const se=W[J];if(se!==void 0)switch(se.length){case 2:s.vertexAttrib2fv(O.location,se);break;case 3:s.vertexAttrib3fv(O.location,se);break;case 4:s.vertexAttrib4fv(O.location,se);break;default:s.vertexAttrib1fv(O.location,se)}}}}P()}function F(){j();for(const A in r){const V=r[A];for(const B in V){const Y=V[B];for(const ee in Y)g(Y[ee].object),delete Y[ee];delete V[B]}delete r[A]}}function I(A){if(r[A.id]===void 0)return;const V=r[A.id];for(const B in V){const Y=V[B];for(const ee in Y)g(Y[ee].object),delete Y[ee];delete V[B]}delete r[A.id]}function k(A){for(const V in r){const B=r[V];if(B[A.id]===void 0)continue;const Y=B[A.id];for(const ee in Y)g(Y[ee].object),delete Y[ee];delete B[A.id]}}function j(){N(),u=!0,l!==a&&(l=a,p(l.object))}function N(){a.geometry=null,a.program=null,a.wireframe=!1}return{setup:d,reset:j,resetDefaultState:N,dispose:F,releaseStatesOfGeometry:I,releaseStatesOfProgram:k,initAttributes:w,enableAttribute:y,disableUnusedAttributes:P}}function kM(s,e,t){let r;function a(p){r=p}function l(p,g){s.drawArrays(r,p,g),t.update(g,r,1)}function u(p,g,x){x!==0&&(s.drawArraysInstanced(r,p,g,x),t.update(g,r,x))}function d(p,g,x){if(x===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(r,p,0,g,0,x);let S=0;for(let E=0;E<x;E++)S+=g[E];t.update(S,r,1)}function h(p,g,x,_){if(x===0)return;const S=e.get("WEBGL_multi_draw");if(S===null)for(let E=0;E<p.length;E++)u(p[E],g[E],_[E]);else{S.multiDrawArraysInstancedWEBGL(r,p,0,g,0,_,0,x);let E=0;for(let w=0;w<x;w++)E+=g[w]*_[w];t.update(E,r,1)}}this.setMode=a,this.render=l,this.renderInstances=u,this.renderMultiDraw=d,this.renderMultiDrawInstances=h}function OM(s,e,t,r){let a;function l(){if(a!==void 0)return a;if(e.has("EXT_texture_filter_anisotropic")===!0){const k=e.get("EXT_texture_filter_anisotropic");a=s.getParameter(k.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else a=0;return a}function u(k){return!(k!==pi&&r.convert(k)!==s.getParameter(s.IMPLEMENTATION_COLOR_READ_FORMAT))}function d(k){const j=k===na&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(k!==Ki&&r.convert(k)!==s.getParameter(s.IMPLEMENTATION_COLOR_READ_TYPE)&&k!==Wi&&!j)}function h(k){if(k==="highp"){if(s.getShaderPrecisionFormat(s.VERTEX_SHADER,s.HIGH_FLOAT).precision>0&&s.getShaderPrecisionFormat(s.FRAGMENT_SHADER,s.HIGH_FLOAT).precision>0)return"highp";k="mediump"}return k==="mediump"&&s.getShaderPrecisionFormat(s.VERTEX_SHADER,s.MEDIUM_FLOAT).precision>0&&s.getShaderPrecisionFormat(s.FRAGMENT_SHADER,s.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let p=t.precision!==void 0?t.precision:"highp";const g=h(p);g!==p&&(console.warn("THREE.WebGLRenderer:",p,"not supported, using",g,"instead."),p=g);const x=t.logarithmicDepthBuffer===!0,_=t.reverseDepthBuffer===!0&&e.has("EXT_clip_control"),S=s.getParameter(s.MAX_TEXTURE_IMAGE_UNITS),E=s.getParameter(s.MAX_VERTEX_TEXTURE_IMAGE_UNITS),w=s.getParameter(s.MAX_TEXTURE_SIZE),y=s.getParameter(s.MAX_CUBE_MAP_TEXTURE_SIZE),v=s.getParameter(s.MAX_VERTEX_ATTRIBS),P=s.getParameter(s.MAX_VERTEX_UNIFORM_VECTORS),D=s.getParameter(s.MAX_VARYING_VECTORS),R=s.getParameter(s.MAX_FRAGMENT_UNIFORM_VECTORS),F=E>0,I=s.getParameter(s.MAX_SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:l,getMaxPrecision:h,textureFormatReadable:u,textureTypeReadable:d,precision:p,logarithmicDepthBuffer:x,reverseDepthBuffer:_,maxTextures:S,maxVertexTextures:E,maxTextureSize:w,maxCubemapSize:y,maxAttributes:v,maxVertexUniforms:P,maxVaryings:D,maxFragmentUniforms:R,vertexTextures:F,maxSamples:I}}function zM(s){const e=this;let t=null,r=0,a=!1,l=!1;const u=new es,d=new ht,h={value:null,needsUpdate:!1};this.uniform=h,this.numPlanes=0,this.numIntersection=0,this.init=function(x,_){const S=x.length!==0||_||r!==0||a;return a=_,r=x.length,S},this.beginShadows=function(){l=!0,g(null)},this.endShadows=function(){l=!1},this.setGlobalState=function(x,_){t=g(x,_,0)},this.setState=function(x,_,S){const E=x.clippingPlanes,w=x.clipIntersection,y=x.clipShadows,v=s.get(x);if(!a||E===null||E.length===0||l&&!y)l?g(null):p();else{const P=l?0:r,D=P*4;let R=v.clippingState||null;h.value=R,R=g(E,_,D,S);for(let F=0;F!==D;++F)R[F]=t[F];v.clippingState=R,this.numIntersection=w?this.numPlanes:0,this.numPlanes+=P}};function p(){h.value!==t&&(h.value=t,h.needsUpdate=r>0),e.numPlanes=r,e.numIntersection=0}function g(x,_,S,E){const w=x!==null?x.length:0;let y=null;if(w!==0){if(y=h.value,E!==!0||y===null){const v=S+w*4,P=_.matrixWorldInverse;d.getNormalMatrix(P),(y===null||y.length<v)&&(y=new Float32Array(v));for(let D=0,R=S;D!==w;++D,R+=4)u.copy(x[D]).applyMatrix4(P,d),u.normal.toArray(y,R),y[R+3]=u.constant}h.value=y,h.needsUpdate=!0}return e.numPlanes=w,e.numIntersection=0,y}}function BM(s){let e=new WeakMap;function t(u,d){return d===Dd?u.mapping=to:d===Id&&(u.mapping=no),u}function r(u){if(u&&u.isTexture){const d=u.mapping;if(d===Dd||d===Id)if(e.has(u)){const h=e.get(u).texture;return t(h,u.mapping)}else{const h=u.image;if(h&&h.height>0){const p=new by(h.height);return p.fromEquirectangularTexture(s,u),e.set(u,p),u.addEventListener("dispose",a),t(p.texture,u.mapping)}else return null}}return u}function a(u){const d=u.target;d.removeEventListener("dispose",a);const h=e.get(d);h!==void 0&&(e.delete(d),h.dispose())}function l(){e=new WeakMap}return{get:r,dispose:l}}const $s=4,$m=[.125,.215,.35,.446,.526,.582],is=20,gd=new lg,qm=new yt;let vd=null,xd=0,_d=0,yd=!1;const ts=(1+Math.sqrt(5))/2,Ws=1/ts,Km=[new K(-ts,Ws,0),new K(ts,Ws,0),new K(-Ws,0,ts),new K(Ws,0,ts),new K(0,ts,-Ws),new K(0,ts,Ws),new K(-1,1,-1),new K(1,1,-1),new K(-1,1,1),new K(1,1,1)];class Zm{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._lodPlanes=[],this._sizeLods=[],this._sigmas=[],this._blurMaterial=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._compileMaterial(this._blurMaterial)}fromScene(e,t=0,r=.1,a=100){vd=this._renderer.getRenderTarget(),xd=this._renderer.getActiveCubeFace(),_d=this._renderer.getActiveMipmapLevel(),yd=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(256);const l=this._allocateTargets();return l.depthBuffer=!0,this._sceneToCubeUV(e,r,a,l),t>0&&this._blur(l,0,0,t),this._applyPMREM(l),this._cleanup(l),l}fromEquirectangular(e,t=null){return this._fromTexture(e,t)}fromCubemap(e,t=null){return this._fromTexture(e,t)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=e0(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=Qm(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose()}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodPlanes.length;e++)this._lodPlanes[e].dispose()}_cleanup(e){this._renderer.setRenderTarget(vd,xd,_d),this._renderer.xr.enabled=yd,e.scissorTest=!1,Ol(e,0,0,e.width,e.height)}_fromTexture(e,t){e.mapping===to||e.mapping===no?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),vd=this._renderer.getRenderTarget(),xd=this._renderer.getActiveCubeFace(),_d=this._renderer.getActiveMipmapLevel(),yd=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const r=t||this._allocateTargets();return this._textureToCubeUV(e,r),this._applyPMREM(r),this._cleanup(r),r}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),t=4*this._cubeSize,r={magFilter:Ei,minFilter:Ei,generateMipmaps:!1,type:na,format:pi,colorSpace:so,depthBuffer:!1},a=Jm(e,t,r);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==t){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=Jm(e,t,r);const{_lodMax:l}=this;({sizeLods:this._sizeLods,lodPlanes:this._lodPlanes,sigmas:this._sigmas}=HM(l)),this._blurMaterial=VM(l,e,t)}return a}_compileMaterial(e){const t=new Tt(this._lodPlanes[0],e);this._renderer.compile(t,gd)}_sceneToCubeUV(e,t,r,a){const d=new ti(90,1,t,r),h=[1,-1,1,1,1,1],p=[1,1,1,-1,-1,-1],g=this._renderer,x=g.autoClear,_=g.toneMapping;g.getClearColor(qm),g.toneMapping=Cr,g.autoClear=!1;const S=new En({name:"PMREM.Background",side:On,depthWrite:!1,depthTest:!1}),E=new Tt(new mi,S);let w=!1;const y=e.background;y?y.isColor&&(S.color.copy(y),e.background=null,w=!0):(S.color.copy(qm),w=!0);for(let v=0;v<6;v++){const P=v%3;P===0?(d.up.set(0,h[v],0),d.lookAt(p[v],0,0)):P===1?(d.up.set(0,0,h[v]),d.lookAt(0,p[v],0)):(d.up.set(0,h[v],0),d.lookAt(0,0,p[v]));const D=this._cubeSize;Ol(a,P*D,v>2?D:0,D,D),g.setRenderTarget(a),w&&g.render(E,d),g.render(e,d)}E.geometry.dispose(),E.material.dispose(),g.toneMapping=_,g.autoClear=x,e.background=y}_textureToCubeUV(e,t){const r=this._renderer,a=e.mapping===to||e.mapping===no;a?(this._cubemapMaterial===null&&(this._cubemapMaterial=e0()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=Qm());const l=a?this._cubemapMaterial:this._equirectMaterial,u=new Tt(this._lodPlanes[0],l),d=l.uniforms;d.envMap.value=e;const h=this._cubeSize;Ol(t,0,0,3*h,2*h),r.setRenderTarget(t),r.render(u,gd)}_applyPMREM(e){const t=this._renderer,r=t.autoClear;t.autoClear=!1;const a=this._lodPlanes.length;for(let l=1;l<a;l++){const u=Math.sqrt(this._sigmas[l]*this._sigmas[l]-this._sigmas[l-1]*this._sigmas[l-1]),d=Km[(a-l-1)%Km.length];this._blur(e,l-1,l,u,d)}t.autoClear=r}_blur(e,t,r,a,l){const u=this._pingPongRenderTarget;this._halfBlur(e,u,t,r,a,"latitudinal",l),this._halfBlur(u,e,r,r,a,"longitudinal",l)}_halfBlur(e,t,r,a,l,u,d){const h=this._renderer,p=this._blurMaterial;u!=="latitudinal"&&u!=="longitudinal"&&console.error("blur direction must be either latitudinal or longitudinal!");const g=3,x=new Tt(this._lodPlanes[a],p),_=p.uniforms,S=this._sizeLods[r]-1,E=isFinite(l)?Math.PI/(2*S):2*Math.PI/(2*is-1),w=l/E,y=isFinite(l)?1+Math.floor(g*w):is;y>is&&console.warn(`sigmaRadians, ${l}, is too large and will clip, as it requested ${y} samples when the maximum is set to ${is}`);const v=[];let P=0;for(let k=0;k<is;++k){const j=k/w,N=Math.exp(-j*j/2);v.push(N),k===0?P+=N:k<y&&(P+=2*N)}for(let k=0;k<v.length;k++)v[k]=v[k]/P;_.envMap.value=e.texture,_.samples.value=y,_.weights.value=v,_.latitudinal.value=u==="latitudinal",d&&(_.poleAxis.value=d);const{_lodMax:D}=this;_.dTheta.value=E,_.mipInt.value=D-r;const R=this._sizeLods[a],F=3*R*(a>D-$s?a-D+$s:0),I=4*(this._cubeSize-R);Ol(t,F,I,3*R,2*R),h.setRenderTarget(t),h.render(x,gd)}}function HM(s){const e=[],t=[],r=[];let a=s;const l=s-$s+1+$m.length;for(let u=0;u<l;u++){const d=Math.pow(2,a);t.push(d);let h=1/d;u>s-$s?h=$m[u-s+$s-1]:u===0&&(h=0),r.push(h);const p=1/(d-2),g=-p,x=1+p,_=[g,g,x,g,x,x,g,g,x,x,g,x],S=6,E=6,w=3,y=2,v=1,P=new Float32Array(w*E*S),D=new Float32Array(y*E*S),R=new Float32Array(v*E*S);for(let I=0;I<S;I++){const k=I%3*2/3-1,j=I>2?0:-1,N=[k,j,0,k+2/3,j,0,k+2/3,j+1,0,k,j,0,k+2/3,j+1,0,k,j+1,0];P.set(N,w*E*I),D.set(_,y*E*I);const A=[I,I,I,I,I,I];R.set(A,v*E*I)}const F=new Yt;F.setAttribute("position",new wi(P,w)),F.setAttribute("uv",new wi(D,y)),F.setAttribute("faceIndex",new wi(R,v)),e.push(F),a>$s&&a--}return{lodPlanes:e,sizeLods:t,sigmas:r}}function Jm(s,e,t){const r=new as(s,e,t);return r.texture.mapping=nc,r.texture.name="PMREM.cubeUv",r.scissorTest=!0,r}function Ol(s,e,t,r,a){s.viewport.set(e,t,r,a),s.scissor.set(e,t,r,a)}function VM(s,e,t){const r=new Float32Array(is),a=new K(0,1,0);return new Pr({name:"SphericalGaussianBlur",defines:{n:is,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/t,CUBEUV_MAX_MIP:`${s}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:r},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:a}},vertexShader:Rf(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:Ar,depthTest:!1,depthWrite:!1})}function Qm(){return new Pr({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:Rf(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:Ar,depthTest:!1,depthWrite:!1})}function e0(){return new Pr({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:Rf(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:Ar,depthTest:!1,depthWrite:!1})}function Rf(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}function GM(s){let e=new WeakMap,t=null;function r(d){if(d&&d.isTexture){const h=d.mapping,p=h===Dd||h===Id,g=h===to||h===no;if(p||g){let x=e.get(d);const _=x!==void 0?x.texture.pmremVersion:0;if(d.isRenderTargetTexture&&d.pmremVersion!==_)return t===null&&(t=new Zm(s)),x=p?t.fromEquirectangular(d,x):t.fromCubemap(d,x),x.texture.pmremVersion=d.pmremVersion,e.set(d,x),x.texture;if(x!==void 0)return x.texture;{const S=d.image;return p&&S&&S.height>0||g&&S&&a(S)?(t===null&&(t=new Zm(s)),x=p?t.fromEquirectangular(d):t.fromCubemap(d),x.texture.pmremVersion=d.pmremVersion,e.set(d,x),d.addEventListener("dispose",l),x.texture):null}}}return d}function a(d){let h=0;const p=6;for(let g=0;g<p;g++)d[g]!==void 0&&h++;return h===p}function l(d){const h=d.target;h.removeEventListener("dispose",l);const p=e.get(h);p!==void 0&&(e.delete(h),p.dispose())}function u(){e=new WeakMap,t!==null&&(t.dispose(),t=null)}return{get:r,dispose:u}}function jM(s){const e={};function t(r){if(e[r]!==void 0)return e[r];let a;switch(r){case"WEBGL_depth_texture":a=s.getExtension("WEBGL_depth_texture")||s.getExtension("MOZ_WEBGL_depth_texture")||s.getExtension("WEBKIT_WEBGL_depth_texture");break;case"EXT_texture_filter_anisotropic":a=s.getExtension("EXT_texture_filter_anisotropic")||s.getExtension("MOZ_EXT_texture_filter_anisotropic")||s.getExtension("WEBKIT_EXT_texture_filter_anisotropic");break;case"WEBGL_compressed_texture_s3tc":a=s.getExtension("WEBGL_compressed_texture_s3tc")||s.getExtension("MOZ_WEBGL_compressed_texture_s3tc")||s.getExtension("WEBKIT_WEBGL_compressed_texture_s3tc");break;case"WEBGL_compressed_texture_pvrtc":a=s.getExtension("WEBGL_compressed_texture_pvrtc")||s.getExtension("WEBKIT_WEBGL_compressed_texture_pvrtc");break;default:a=s.getExtension(r)}return e[r]=a,a}return{has:function(r){return t(r)!==null},init:function(){t("EXT_color_buffer_float"),t("WEBGL_clip_cull_distance"),t("OES_texture_float_linear"),t("EXT_color_buffer_half_float"),t("WEBGL_multisampled_render_to_texture"),t("WEBGL_render_shared_exponent")},get:function(r){const a=t(r);return a===null&&Ys("THREE.WebGLRenderer: "+r+" extension not supported."),a}}}function WM(s,e,t,r){const a={},l=new WeakMap;function u(x){const _=x.target;_.index!==null&&e.remove(_.index);for(const E in _.attributes)e.remove(_.attributes[E]);_.removeEventListener("dispose",u),delete a[_.id];const S=l.get(_);S&&(e.remove(S),l.delete(_)),r.releaseStatesOfGeometry(_),_.isInstancedBufferGeometry===!0&&delete _._maxInstanceCount,t.memory.geometries--}function d(x,_){return a[_.id]===!0||(_.addEventListener("dispose",u),a[_.id]=!0,t.memory.geometries++),_}function h(x){const _=x.attributes;for(const S in _)e.update(_[S],s.ARRAY_BUFFER)}function p(x){const _=[],S=x.index,E=x.attributes.position;let w=0;if(S!==null){const P=S.array;w=S.version;for(let D=0,R=P.length;D<R;D+=3){const F=P[D+0],I=P[D+1],k=P[D+2];_.push(F,I,I,k,k,F)}}else if(E!==void 0){const P=E.array;w=E.version;for(let D=0,R=P.length/3-1;D<R;D+=3){const F=D+0,I=D+1,k=D+2;_.push(F,I,I,k,k,F)}}else return;const y=new(W0(_)?J0:Z0)(_,1);y.version=w;const v=l.get(x);v&&e.remove(v),l.set(x,y)}function g(x){const _=l.get(x);if(_){const S=x.index;S!==null&&_.version<S.version&&p(x)}else p(x);return l.get(x)}return{get:d,update:h,getWireframeAttribute:g}}function XM(s,e,t){let r;function a(_){r=_}let l,u;function d(_){l=_.type,u=_.bytesPerElement}function h(_,S){s.drawElements(r,S,l,_*u),t.update(S,r,1)}function p(_,S,E){E!==0&&(s.drawElementsInstanced(r,S,l,_*u,E),t.update(S,r,E))}function g(_,S,E){if(E===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(r,S,0,l,_,0,E);let y=0;for(let v=0;v<E;v++)y+=S[v];t.update(y,r,1)}function x(_,S,E,w){if(E===0)return;const y=e.get("WEBGL_multi_draw");if(y===null)for(let v=0;v<_.length;v++)p(_[v]/u,S[v],w[v]);else{y.multiDrawElementsInstancedWEBGL(r,S,0,l,_,0,w,0,E);let v=0;for(let P=0;P<E;P++)v+=S[P]*w[P];t.update(v,r,1)}}this.setMode=a,this.setIndex=d,this.render=h,this.renderInstances=p,this.renderMultiDraw=g,this.renderMultiDrawInstances=x}function YM(s){const e={geometries:0,textures:0},t={frame:0,calls:0,triangles:0,points:0,lines:0};function r(l,u,d){switch(t.calls++,u){case s.TRIANGLES:t.triangles+=d*(l/3);break;case s.LINES:t.lines+=d*(l/2);break;case s.LINE_STRIP:t.lines+=d*(l-1);break;case s.LINE_LOOP:t.lines+=d*l;break;case s.POINTS:t.points+=d*l;break;default:console.error("THREE.WebGLInfo: Unknown draw mode:",u);break}}function a(){t.calls=0,t.triangles=0,t.points=0,t.lines=0}return{memory:e,render:t,programs:null,autoReset:!0,reset:a,update:r}}function $M(s,e,t){const r=new WeakMap,a=new $t;function l(u,d,h){const p=u.morphTargetInfluences,g=d.morphAttributes.position||d.morphAttributes.normal||d.morphAttributes.color,x=g!==void 0?g.length:0;let _=r.get(d);if(_===void 0||_.count!==x){let A=function(){j.dispose(),r.delete(d),d.removeEventListener("dispose",A)};var S=A;_!==void 0&&_.texture.dispose();const E=d.morphAttributes.position!==void 0,w=d.morphAttributes.normal!==void 0,y=d.morphAttributes.color!==void 0,v=d.morphAttributes.position||[],P=d.morphAttributes.normal||[],D=d.morphAttributes.color||[];let R=0;E===!0&&(R=1),w===!0&&(R=2),y===!0&&(R=3);let F=d.attributes.position.count*R,I=1;F>e.maxTextureSize&&(I=Math.ceil(F/e.maxTextureSize),F=e.maxTextureSize);const k=new Float32Array(F*I*4*x),j=new Y0(k,F,I,x);j.type=Wi,j.needsUpdate=!0;const N=R*4;for(let V=0;V<x;V++){const B=v[V],Y=P[V],ee=D[V],ce=F*I*4*V;for(let W=0;W<B.count;W++){const J=W*N;E===!0&&(a.fromBufferAttribute(B,W),k[ce+J+0]=a.x,k[ce+J+1]=a.y,k[ce+J+2]=a.z,k[ce+J+3]=0),w===!0&&(a.fromBufferAttribute(Y,W),k[ce+J+4]=a.x,k[ce+J+5]=a.y,k[ce+J+6]=a.z,k[ce+J+7]=0),y===!0&&(a.fromBufferAttribute(ee,W),k[ce+J+8]=a.x,k[ce+J+9]=a.y,k[ce+J+10]=a.z,k[ce+J+11]=ee.itemSize===4?a.w:1)}}_={count:x,texture:j,size:new Ke(F,I)},r.set(d,_),d.addEventListener("dispose",A)}if(u.isInstancedMesh===!0&&u.morphTexture!==null)h.getUniforms().setValue(s,"morphTexture",u.morphTexture,t);else{let E=0;for(let y=0;y<p.length;y++)E+=p[y];const w=d.morphTargetsRelative?1:1-E;h.getUniforms().setValue(s,"morphTargetBaseInfluence",w),h.getUniforms().setValue(s,"morphTargetInfluences",p)}h.getUniforms().setValue(s,"morphTargetsTexture",_.texture,t),h.getUniforms().setValue(s,"morphTargetsTextureSize",_.size)}return{update:l}}function qM(s,e,t,r){let a=new WeakMap;function l(h){const p=r.render.frame,g=h.geometry,x=e.get(h,g);if(a.get(x)!==p&&(e.update(x),a.set(x,p)),h.isInstancedMesh&&(h.hasEventListener("dispose",d)===!1&&h.addEventListener("dispose",d),a.get(h)!==p&&(t.update(h.instanceMatrix,s.ARRAY_BUFFER),h.instanceColor!==null&&t.update(h.instanceColor,s.ARRAY_BUFFER),a.set(h,p))),h.isSkinnedMesh){const _=h.skeleton;a.get(_)!==p&&(_.update(),a.set(_,p))}return x}function u(){a=new WeakMap}function d(h){const p=h.target;p.removeEventListener("dispose",d),t.remove(p.instanceMatrix),p.instanceColor!==null&&t.remove(p.instanceColor)}return{update:l,dispose:u}}const ug=new zn,t0=new ng(1,1),dg=new Y0,fg=new uy,hg=new tg,n0=[],i0=[],r0=new Float32Array(16),s0=new Float32Array(9),o0=new Float32Array(4);function uo(s,e,t){const r=s[0];if(r<=0||r>0)return s;const a=e*t;let l=n0[a];if(l===void 0&&(l=new Float32Array(a),n0[a]=l),e!==0){r.toArray(l,0);for(let u=1,d=0;u!==e;++u)d+=t,s[u].toArray(l,d)}return l}function nn(s,e){if(s.length!==e.length)return!1;for(let t=0,r=s.length;t<r;t++)if(s[t]!==e[t])return!1;return!0}function rn(s,e){for(let t=0,r=e.length;t<r;t++)s[t]=e[t]}function rc(s,e){let t=i0[e];t===void 0&&(t=new Int32Array(e),i0[e]=t);for(let r=0;r!==e;++r)t[r]=s.allocateTextureUnit();return t}function KM(s,e){const t=this.cache;t[0]!==e&&(s.uniform1f(this.addr,e),t[0]=e)}function ZM(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(s.uniform2f(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(nn(t,e))return;s.uniform2fv(this.addr,e),rn(t,e)}}function JM(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(s.uniform3f(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else if(e.r!==void 0)(t[0]!==e.r||t[1]!==e.g||t[2]!==e.b)&&(s.uniform3f(this.addr,e.r,e.g,e.b),t[0]=e.r,t[1]=e.g,t[2]=e.b);else{if(nn(t,e))return;s.uniform3fv(this.addr,e),rn(t,e)}}function QM(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(s.uniform4f(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(nn(t,e))return;s.uniform4fv(this.addr,e),rn(t,e)}}function eE(s,e){const t=this.cache,r=e.elements;if(r===void 0){if(nn(t,e))return;s.uniformMatrix2fv(this.addr,!1,e),rn(t,e)}else{if(nn(t,r))return;o0.set(r),s.uniformMatrix2fv(this.addr,!1,o0),rn(t,r)}}function tE(s,e){const t=this.cache,r=e.elements;if(r===void 0){if(nn(t,e))return;s.uniformMatrix3fv(this.addr,!1,e),rn(t,e)}else{if(nn(t,r))return;s0.set(r),s.uniformMatrix3fv(this.addr,!1,s0),rn(t,r)}}function nE(s,e){const t=this.cache,r=e.elements;if(r===void 0){if(nn(t,e))return;s.uniformMatrix4fv(this.addr,!1,e),rn(t,e)}else{if(nn(t,r))return;r0.set(r),s.uniformMatrix4fv(this.addr,!1,r0),rn(t,r)}}function iE(s,e){const t=this.cache;t[0]!==e&&(s.uniform1i(this.addr,e),t[0]=e)}function rE(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(s.uniform2i(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(nn(t,e))return;s.uniform2iv(this.addr,e),rn(t,e)}}function sE(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(s.uniform3i(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(nn(t,e))return;s.uniform3iv(this.addr,e),rn(t,e)}}function oE(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(s.uniform4i(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(nn(t,e))return;s.uniform4iv(this.addr,e),rn(t,e)}}function aE(s,e){const t=this.cache;t[0]!==e&&(s.uniform1ui(this.addr,e),t[0]=e)}function lE(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y)&&(s.uniform2ui(this.addr,e.x,e.y),t[0]=e.x,t[1]=e.y);else{if(nn(t,e))return;s.uniform2uiv(this.addr,e),rn(t,e)}}function cE(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z)&&(s.uniform3ui(this.addr,e.x,e.y,e.z),t[0]=e.x,t[1]=e.y,t[2]=e.z);else{if(nn(t,e))return;s.uniform3uiv(this.addr,e),rn(t,e)}}function uE(s,e){const t=this.cache;if(e.x!==void 0)(t[0]!==e.x||t[1]!==e.y||t[2]!==e.z||t[3]!==e.w)&&(s.uniform4ui(this.addr,e.x,e.y,e.z,e.w),t[0]=e.x,t[1]=e.y,t[2]=e.z,t[3]=e.w);else{if(nn(t,e))return;s.uniform4uiv(this.addr,e),rn(t,e)}}function dE(s,e,t){const r=this.cache,a=t.allocateTextureUnit();r[0]!==a&&(s.uniform1i(this.addr,a),r[0]=a);let l;this.type===s.SAMPLER_2D_SHADOW?(t0.compareFunction=j0,l=t0):l=ug,t.setTexture2D(e||l,a)}function fE(s,e,t){const r=this.cache,a=t.allocateTextureUnit();r[0]!==a&&(s.uniform1i(this.addr,a),r[0]=a),t.setTexture3D(e||fg,a)}function hE(s,e,t){const r=this.cache,a=t.allocateTextureUnit();r[0]!==a&&(s.uniform1i(this.addr,a),r[0]=a),t.setTextureCube(e||hg,a)}function pE(s,e,t){const r=this.cache,a=t.allocateTextureUnit();r[0]!==a&&(s.uniform1i(this.addr,a),r[0]=a),t.setTexture2DArray(e||dg,a)}function mE(s){switch(s){case 5126:return KM;case 35664:return ZM;case 35665:return JM;case 35666:return QM;case 35674:return eE;case 35675:return tE;case 35676:return nE;case 5124:case 35670:return iE;case 35667:case 35671:return rE;case 35668:case 35672:return sE;case 35669:case 35673:return oE;case 5125:return aE;case 36294:return lE;case 36295:return cE;case 36296:return uE;case 35678:case 36198:case 36298:case 36306:case 35682:return dE;case 35679:case 36299:case 36307:return fE;case 35680:case 36300:case 36308:case 36293:return hE;case 36289:case 36303:case 36311:case 36292:return pE}}function gE(s,e){s.uniform1fv(this.addr,e)}function vE(s,e){const t=uo(e,this.size,2);s.uniform2fv(this.addr,t)}function xE(s,e){const t=uo(e,this.size,3);s.uniform3fv(this.addr,t)}function _E(s,e){const t=uo(e,this.size,4);s.uniform4fv(this.addr,t)}function yE(s,e){const t=uo(e,this.size,4);s.uniformMatrix2fv(this.addr,!1,t)}function SE(s,e){const t=uo(e,this.size,9);s.uniformMatrix3fv(this.addr,!1,t)}function ME(s,e){const t=uo(e,this.size,16);s.uniformMatrix4fv(this.addr,!1,t)}function EE(s,e){s.uniform1iv(this.addr,e)}function wE(s,e){s.uniform2iv(this.addr,e)}function TE(s,e){s.uniform3iv(this.addr,e)}function bE(s,e){s.uniform4iv(this.addr,e)}function AE(s,e){s.uniform1uiv(this.addr,e)}function CE(s,e){s.uniform2uiv(this.addr,e)}function RE(s,e){s.uniform3uiv(this.addr,e)}function PE(s,e){s.uniform4uiv(this.addr,e)}function NE(s,e,t){const r=this.cache,a=e.length,l=rc(t,a);nn(r,l)||(s.uniform1iv(this.addr,l),rn(r,l));for(let u=0;u!==a;++u)t.setTexture2D(e[u]||ug,l[u])}function LE(s,e,t){const r=this.cache,a=e.length,l=rc(t,a);nn(r,l)||(s.uniform1iv(this.addr,l),rn(r,l));for(let u=0;u!==a;++u)t.setTexture3D(e[u]||fg,l[u])}function DE(s,e,t){const r=this.cache,a=e.length,l=rc(t,a);nn(r,l)||(s.uniform1iv(this.addr,l),rn(r,l));for(let u=0;u!==a;++u)t.setTextureCube(e[u]||hg,l[u])}function IE(s,e,t){const r=this.cache,a=e.length,l=rc(t,a);nn(r,l)||(s.uniform1iv(this.addr,l),rn(r,l));for(let u=0;u!==a;++u)t.setTexture2DArray(e[u]||dg,l[u])}function UE(s){switch(s){case 5126:return gE;case 35664:return vE;case 35665:return xE;case 35666:return _E;case 35674:return yE;case 35675:return SE;case 35676:return ME;case 5124:case 35670:return EE;case 35667:case 35671:return wE;case 35668:case 35672:return TE;case 35669:case 35673:return bE;case 5125:return AE;case 36294:return CE;case 36295:return RE;case 36296:return PE;case 35678:case 36198:case 36298:case 36306:case 35682:return NE;case 35679:case 36299:case 36307:return LE;case 35680:case 36300:case 36308:case 36293:return DE;case 36289:case 36303:case 36311:case 36292:return IE}}class FE{constructor(e,t,r){this.id=e,this.addr=r,this.cache=[],this.type=t.type,this.setValue=mE(t.type)}}class kE{constructor(e,t,r){this.id=e,this.addr=r,this.cache=[],this.type=t.type,this.size=t.size,this.setValue=UE(t.type)}}class OE{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,t,r){const a=this.seq;for(let l=0,u=a.length;l!==u;++l){const d=a[l];d.setValue(e,t[d.id],r)}}}const Sd=/(\w+)(\])?(\[|\.)?/g;function a0(s,e){s.seq.push(e),s.map[e.id]=e}function zE(s,e,t){const r=s.name,a=r.length;for(Sd.lastIndex=0;;){const l=Sd.exec(r),u=Sd.lastIndex;let d=l[1];const h=l[2]==="]",p=l[3];if(h&&(d=d|0),p===void 0||p==="["&&u+2===a){a0(t,p===void 0?new FE(d,s,e):new kE(d,s,e));break}else{let x=t.map[d];x===void 0&&(x=new OE(d),a0(t,x)),t=x}}}class Yl{constructor(e,t){this.seq=[],this.map={};const r=e.getProgramParameter(t,e.ACTIVE_UNIFORMS);for(let a=0;a<r;++a){const l=e.getActiveUniform(t,a),u=e.getUniformLocation(t,l.name);zE(l,u,this)}}setValue(e,t,r,a){const l=this.map[t];l!==void 0&&l.setValue(e,r,a)}setOptional(e,t,r){const a=t[r];a!==void 0&&this.setValue(e,r,a)}static upload(e,t,r,a){for(let l=0,u=t.length;l!==u;++l){const d=t[l],h=r[d.id];h.needsUpdate!==!1&&d.setValue(e,h.value,a)}}static seqWithValue(e,t){const r=[];for(let a=0,l=e.length;a!==l;++a){const u=e[a];u.id in t&&r.push(u)}return r}}function l0(s,e,t){const r=s.createShader(e);return s.shaderSource(r,t),s.compileShader(r),r}const BE=37297;let HE=0;function VE(s,e){const t=s.split(`
`),r=[],a=Math.max(e-6,0),l=Math.min(e+6,t.length);for(let u=a;u<l;u++){const d=u+1;r.push(`${d===e?">":" "} ${d}: ${t[u]}`)}return r.join(`
`)}const c0=new ht;function GE(s){Pt._getMatrix(c0,Pt.workingColorSpace,s);const e=`mat3( ${c0.elements.map(t=>t.toFixed(4))} )`;switch(Pt.getTransfer(s)){case $l:return[e,"LinearTransferOETF"];case It:return[e,"sRGBTransferOETF"];default:return console.warn("THREE.WebGLProgram: Unsupported color space: ",s),[e,"LinearTransferOETF"]}}function u0(s,e,t){const r=s.getShaderParameter(e,s.COMPILE_STATUS),a=s.getShaderInfoLog(e).trim();if(r&&a==="")return"";const l=/ERROR: 0:(\d+)/.exec(a);if(l){const u=parseInt(l[1]);return t.toUpperCase()+`

`+a+`

`+VE(s.getShaderSource(e),u)}else return a}function jE(s,e){const t=GE(e);return[`vec4 ${s}( vec4 value ) {`,`	return ${t[1]}( vec4( value.rgb * ${t[0]}, value.a ) );`,"}"].join(`
`)}function WE(s,e){let t;switch(e){case S_:t="Linear";break;case M_:t="Reinhard";break;case E_:t="Cineon";break;case w_:t="ACESFilmic";break;case b_:t="AgX";break;case A_:t="Neutral";break;case T_:t="Custom";break;default:console.warn("THREE.WebGLProgram: Unsupported toneMapping:",e),t="Linear"}return"vec3 "+s+"( vec3 color ) { return "+t+"ToneMapping( color ); }"}const zl=new K;function XE(){Pt.getLuminanceCoefficients(zl);const s=zl.x.toFixed(4),e=zl.y.toFixed(4),t=zl.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${s}, ${e}, ${t} );`,"	return dot( weights, rgb );","}"].join(`
`)}function YE(s){return[s.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",s.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Ko).join(`
`)}function $E(s){const e=[];for(const t in s){const r=s[t];r!==!1&&e.push("#define "+t+" "+r)}return e.join(`
`)}function qE(s,e){const t={},r=s.getProgramParameter(e,s.ACTIVE_ATTRIBUTES);for(let a=0;a<r;a++){const l=s.getActiveAttrib(e,a),u=l.name;let d=1;l.type===s.FLOAT_MAT2&&(d=2),l.type===s.FLOAT_MAT3&&(d=3),l.type===s.FLOAT_MAT4&&(d=4),t[u]={type:l.type,location:s.getAttribLocation(e,u),locationSize:d}}return t}function Ko(s){return s!==""}function d0(s,e){const t=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return s.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,t).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function f0(s,e){return s.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const KE=/^[ \t]*#include +<([\w\d./]+)>/gm;function df(s){return s.replace(KE,JE)}const ZE=new Map;function JE(s,e){let t=mt[e];if(t===void 0){const r=ZE.get(e);if(r!==void 0)t=mt[r],console.warn('THREE.WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,r);else throw new Error("Can not resolve #include <"+e+">")}return df(t)}const QE=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function h0(s){return s.replace(QE,ew)}function ew(s,e,t,r){let a="";for(let l=parseInt(e);l<parseInt(t);l++)a+=r.replace(/\[\s*i\s*\]/g,"[ "+l+" ]").replace(/UNROLLED_LOOP_INDEX/g,l);return a}function p0(s){let e=`precision ${s.precision} float;
	precision ${s.precision} int;
	precision ${s.precision} sampler2D;
	precision ${s.precision} samplerCube;
	precision ${s.precision} sampler3D;
	precision ${s.precision} sampler2DArray;
	precision ${s.precision} sampler2DShadow;
	precision ${s.precision} samplerCubeShadow;
	precision ${s.precision} sampler2DArrayShadow;
	precision ${s.precision} isampler2D;
	precision ${s.precision} isampler3D;
	precision ${s.precision} isamplerCube;
	precision ${s.precision} isampler2DArray;
	precision ${s.precision} usampler2D;
	precision ${s.precision} usampler3D;
	precision ${s.precision} usamplerCube;
	precision ${s.precision} usampler2DArray;
	`;return s.precision==="highp"?e+=`
#define HIGH_PRECISION`:s.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:s.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}function tw(s){let e="SHADOWMAP_TYPE_BASIC";return s.shadowMapType===P0?e="SHADOWMAP_TYPE_PCF":s.shadowMapType===e_?e="SHADOWMAP_TYPE_PCF_SOFT":s.shadowMapType===Gi&&(e="SHADOWMAP_TYPE_VSM"),e}function nw(s){let e="ENVMAP_TYPE_CUBE";if(s.envMap)switch(s.envMapMode){case to:case no:e="ENVMAP_TYPE_CUBE";break;case nc:e="ENVMAP_TYPE_CUBE_UV";break}return e}function iw(s){let e="ENVMAP_MODE_REFLECTION";if(s.envMap)switch(s.envMapMode){case no:e="ENVMAP_MODE_REFRACTION";break}return e}function rw(s){let e="ENVMAP_BLENDING_NONE";if(s.envMap)switch(s.combine){case N0:e="ENVMAP_BLENDING_MULTIPLY";break;case __:e="ENVMAP_BLENDING_MIX";break;case y_:e="ENVMAP_BLENDING_ADD";break}return e}function sw(s){const e=s.envMapCubeUVHeight;if(e===null)return null;const t=Math.log2(e)-2,r=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,t),112)),texelHeight:r,maxMip:t}}function ow(s,e,t,r){const a=s.getContext(),l=t.defines;let u=t.vertexShader,d=t.fragmentShader;const h=tw(t),p=nw(t),g=iw(t),x=rw(t),_=sw(t),S=YE(t),E=$E(l),w=a.createProgram();let y,v,P=t.glslVersion?"#version "+t.glslVersion+`
`:"";t.isRawShaderMaterial?(y=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,E].filter(Ko).join(`
`),y.length>0&&(y+=`
`),v=["#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,E].filter(Ko).join(`
`),v.length>0&&(v+=`
`)):(y=[p0(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,E,t.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",t.batching?"#define USE_BATCHING":"",t.batchingColor?"#define USE_BATCHING_COLOR":"",t.instancing?"#define USE_INSTANCING":"",t.instancingColor?"#define USE_INSTANCING_COLOR":"",t.instancingMorph?"#define USE_INSTANCING_MORPH":"",t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.map?"#define USE_MAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+g:"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.displacementMap?"#define USE_DISPLACEMENTMAP":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.mapUv?"#define MAP_UV "+t.mapUv:"",t.alphaMapUv?"#define ALPHAMAP_UV "+t.alphaMapUv:"",t.lightMapUv?"#define LIGHTMAP_UV "+t.lightMapUv:"",t.aoMapUv?"#define AOMAP_UV "+t.aoMapUv:"",t.emissiveMapUv?"#define EMISSIVEMAP_UV "+t.emissiveMapUv:"",t.bumpMapUv?"#define BUMPMAP_UV "+t.bumpMapUv:"",t.normalMapUv?"#define NORMALMAP_UV "+t.normalMapUv:"",t.displacementMapUv?"#define DISPLACEMENTMAP_UV "+t.displacementMapUv:"",t.metalnessMapUv?"#define METALNESSMAP_UV "+t.metalnessMapUv:"",t.roughnessMapUv?"#define ROUGHNESSMAP_UV "+t.roughnessMapUv:"",t.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+t.anisotropyMapUv:"",t.clearcoatMapUv?"#define CLEARCOATMAP_UV "+t.clearcoatMapUv:"",t.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+t.clearcoatNormalMapUv:"",t.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+t.clearcoatRoughnessMapUv:"",t.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+t.iridescenceMapUv:"",t.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+t.iridescenceThicknessMapUv:"",t.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+t.sheenColorMapUv:"",t.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+t.sheenRoughnessMapUv:"",t.specularMapUv?"#define SPECULARMAP_UV "+t.specularMapUv:"",t.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+t.specularColorMapUv:"",t.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+t.specularIntensityMapUv:"",t.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+t.transmissionMapUv:"",t.thicknessMapUv?"#define THICKNESSMAP_UV "+t.thicknessMapUv:"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.flatShading?"#define FLAT_SHADED":"",t.skinning?"#define USE_SKINNING":"",t.morphTargets?"#define USE_MORPHTARGETS":"",t.morphNormals&&t.flatShading===!1?"#define USE_MORPHNORMALS":"",t.morphColors?"#define USE_MORPHCOLORS":"",t.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+t.morphTextureStride:"",t.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+t.morphTargetsCount:"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+h:"",t.sizeAttenuation?"#define USE_SIZEATTENUATION":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.logarithmicDepthBuffer?"#define USE_LOGDEPTHBUF":"",t.reverseDepthBuffer?"#define USE_REVERSEDEPTHBUF":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Ko).join(`
`),v=[p0(t),"#define SHADER_TYPE "+t.shaderType,"#define SHADER_NAME "+t.shaderName,E,t.useFog&&t.fog?"#define USE_FOG":"",t.useFog&&t.fogExp2?"#define FOG_EXP2":"",t.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",t.map?"#define USE_MAP":"",t.matcap?"#define USE_MATCAP":"",t.envMap?"#define USE_ENVMAP":"",t.envMap?"#define "+p:"",t.envMap?"#define "+g:"",t.envMap?"#define "+x:"",_?"#define CUBEUV_TEXEL_WIDTH "+_.texelWidth:"",_?"#define CUBEUV_TEXEL_HEIGHT "+_.texelHeight:"",_?"#define CUBEUV_MAX_MIP "+_.maxMip+".0":"",t.lightMap?"#define USE_LIGHTMAP":"",t.aoMap?"#define USE_AOMAP":"",t.bumpMap?"#define USE_BUMPMAP":"",t.normalMap?"#define USE_NORMALMAP":"",t.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",t.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",t.emissiveMap?"#define USE_EMISSIVEMAP":"",t.anisotropy?"#define USE_ANISOTROPY":"",t.anisotropyMap?"#define USE_ANISOTROPYMAP":"",t.clearcoat?"#define USE_CLEARCOAT":"",t.clearcoatMap?"#define USE_CLEARCOATMAP":"",t.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",t.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",t.dispersion?"#define USE_DISPERSION":"",t.iridescence?"#define USE_IRIDESCENCE":"",t.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",t.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",t.specularMap?"#define USE_SPECULARMAP":"",t.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",t.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",t.roughnessMap?"#define USE_ROUGHNESSMAP":"",t.metalnessMap?"#define USE_METALNESSMAP":"",t.alphaMap?"#define USE_ALPHAMAP":"",t.alphaTest?"#define USE_ALPHATEST":"",t.alphaHash?"#define USE_ALPHAHASH":"",t.sheen?"#define USE_SHEEN":"",t.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",t.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",t.transmission?"#define USE_TRANSMISSION":"",t.transmissionMap?"#define USE_TRANSMISSIONMAP":"",t.thicknessMap?"#define USE_THICKNESSMAP":"",t.vertexTangents&&t.flatShading===!1?"#define USE_TANGENT":"",t.vertexColors||t.instancingColor||t.batchingColor?"#define USE_COLOR":"",t.vertexAlphas?"#define USE_COLOR_ALPHA":"",t.vertexUv1s?"#define USE_UV1":"",t.vertexUv2s?"#define USE_UV2":"",t.vertexUv3s?"#define USE_UV3":"",t.pointsUvs?"#define USE_POINTS_UV":"",t.gradientMap?"#define USE_GRADIENTMAP":"",t.flatShading?"#define FLAT_SHADED":"",t.doubleSided?"#define DOUBLE_SIDED":"",t.flipSided?"#define FLIP_SIDED":"",t.shadowMapEnabled?"#define USE_SHADOWMAP":"",t.shadowMapEnabled?"#define "+h:"",t.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",t.numLightProbes>0?"#define USE_LIGHT_PROBES":"",t.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",t.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",t.logarithmicDepthBuffer?"#define USE_LOGDEPTHBUF":"",t.reverseDepthBuffer?"#define USE_REVERSEDEPTHBUF":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",t.toneMapping!==Cr?"#define TONE_MAPPING":"",t.toneMapping!==Cr?mt.tonemapping_pars_fragment:"",t.toneMapping!==Cr?WE("toneMapping",t.toneMapping):"",t.dithering?"#define DITHERING":"",t.opaque?"#define OPAQUE":"",mt.colorspace_pars_fragment,jE("linearToOutputTexel",t.outputColorSpace),XE(),t.useDepthPacking?"#define DEPTH_PACKING "+t.depthPacking:"",`
`].filter(Ko).join(`
`)),u=df(u),u=d0(u,t),u=f0(u,t),d=df(d),d=d0(d,t),d=f0(d,t),u=h0(u),d=h0(d),t.isRawShaderMaterial!==!0&&(P=`#version 300 es
`,y=[S,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+y,v=["#define varying in",t.glslVersion===vm?"":"layout(location = 0) out highp vec4 pc_fragColor;",t.glslVersion===vm?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+v);const D=P+y+u,R=P+v+d,F=l0(a,a.VERTEX_SHADER,D),I=l0(a,a.FRAGMENT_SHADER,R);a.attachShader(w,F),a.attachShader(w,I),t.index0AttributeName!==void 0?a.bindAttribLocation(w,0,t.index0AttributeName):t.morphTargets===!0&&a.bindAttribLocation(w,0,"position"),a.linkProgram(w);function k(V){if(s.debug.checkShaderErrors){const B=a.getProgramInfoLog(w).trim(),Y=a.getShaderInfoLog(F).trim(),ee=a.getShaderInfoLog(I).trim();let ce=!0,W=!0;if(a.getProgramParameter(w,a.LINK_STATUS)===!1)if(ce=!1,typeof s.debug.onShaderError=="function")s.debug.onShaderError(a,w,F,I);else{const J=u0(a,F,"vertex"),O=u0(a,I,"fragment");console.error("THREE.WebGLProgram: Shader Error "+a.getError()+" - VALIDATE_STATUS "+a.getProgramParameter(w,a.VALIDATE_STATUS)+`

Material Name: `+V.name+`
Material Type: `+V.type+`

Program Info Log: `+B+`
`+J+`
`+O)}else B!==""?console.warn("THREE.WebGLProgram: Program Info Log:",B):(Y===""||ee==="")&&(W=!1);W&&(V.diagnostics={runnable:ce,programLog:B,vertexShader:{log:Y,prefix:y},fragmentShader:{log:ee,prefix:v}})}a.deleteShader(F),a.deleteShader(I),j=new Yl(a,w),N=qE(a,w)}let j;this.getUniforms=function(){return j===void 0&&k(this),j};let N;this.getAttributes=function(){return N===void 0&&k(this),N};let A=t.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return A===!1&&(A=a.getProgramParameter(w,BE)),A},this.destroy=function(){r.releaseStatesOfProgram(this),a.deleteProgram(w),this.program=void 0},this.type=t.shaderType,this.name=t.shaderName,this.id=HE++,this.cacheKey=e,this.usedTimes=1,this.program=w,this.vertexShader=F,this.fragmentShader=I,this}let aw=0;class lw{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e){const t=e.vertexShader,r=e.fragmentShader,a=this._getShaderStage(t),l=this._getShaderStage(r),u=this._getShaderCacheForMaterial(e);return u.has(a)===!1&&(u.add(a),a.usedTimes++),u.has(l)===!1&&(u.add(l),l.usedTimes++),this}remove(e){const t=this.materialCache.get(e);for(const r of t)r.usedTimes--,r.usedTimes===0&&this.shaderCache.delete(r.code);return this.materialCache.delete(e),this}getVertexShaderID(e){return this._getShaderStage(e.vertexShader).id}getFragmentShaderID(e){return this._getShaderStage(e.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const t=this.materialCache;let r=t.get(e);return r===void 0&&(r=new Set,t.set(e,r)),r}_getShaderStage(e){const t=this.shaderCache;let r=t.get(e);return r===void 0&&(r=new cw(e),t.set(e,r)),r}}class cw{constructor(e){this.id=aw++,this.code=e,this.usedTimes=0}}function uw(s,e,t,r,a,l,u){const d=new q0,h=new lw,p=new Set,g=[],x=a.logarithmicDepthBuffer,_=a.vertexTextures;let S=a.precision;const E={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distanceRGBA",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function w(N){return p.add(N),N===0?"uv":`uv${N}`}function y(N,A,V,B,Y){const ee=B.fog,ce=Y.geometry,W=N.isMeshStandardMaterial?B.environment:null,J=(N.isMeshStandardMaterial?t:e).get(N.envMap||W),O=J&&J.mapping===nc?J.image.height:null,ae=E[N.type];N.precision!==null&&(S=a.getMaxPrecision(N.precision),S!==N.precision&&console.warn("THREE.WebGLProgram.getParameters:",N.precision,"not supported, using",S,"instead."));const se=ce.morphAttributes.position||ce.morphAttributes.normal||ce.morphAttributes.color,z=se!==void 0?se.length:0;let oe=0;ce.morphAttributes.position!==void 0&&(oe=1),ce.morphAttributes.normal!==void 0&&(oe=2),ce.morphAttributes.color!==void 0&&(oe=3);let Ne,ne,fe,Me;if(ae){const Et=Mi[ae];Ne=Et.vertexShader,ne=Et.fragmentShader}else Ne=N.vertexShader,ne=N.fragmentShader,h.update(N),fe=h.getVertexShaderID(N),Me=h.getFragmentShaderID(N);const xe=s.getRenderTarget(),Re=s.state.buffers.depth.getReversed(),Oe=Y.isInstancedMesh===!0,et=Y.isBatchedMesh===!0,Nt=!!N.map,gt=!!N.matcap,Lt=!!J,X=!!N.aoMap,sn=!!N.lightMap,pt=!!N.bumpMap,ft=!!N.normalMap,Ze=!!N.displacementMap,bt=!!N.emissiveMap,be=!!N.metalnessMap,L=!!N.roughnessMap,b=N.anisotropy>0,Z=N.clearcoat>0,pe=N.dispersion>0,ge=N.iridescence>0,me=N.sheen>0,Ve=N.transmission>0,Ae=b&&!!N.anisotropyMap,Fe=Z&&!!N.clearcoatMap,lt=Z&&!!N.clearcoatNormalMap,ye=Z&&!!N.clearcoatRoughnessMap,Ce=ge&&!!N.iridescenceMap,Xe=ge&&!!N.iridescenceThicknessMap,Je=me&&!!N.sheenColorMap,De=me&&!!N.sheenRoughnessMap,ct=!!N.specularMap,Be=!!N.specularColorMap,ke=!!N.specularIntensityMap,H=Ve&&!!N.transmissionMap,Ee=Ve&&!!N.thicknessMap,re=!!N.gradientMap,he=!!N.alphaMap,Pe=N.alphaTest>0,Ie=!!N.alphaHash,ut=!!N.extensions;let kt=Cr;N.toneMapped&&(xe===null||xe.isXRRenderTarget===!0)&&(kt=s.toneMapping);const Qt={shaderID:ae,shaderType:N.type,shaderName:N.name,vertexShader:Ne,fragmentShader:ne,defines:N.defines,customVertexShaderID:fe,customFragmentShaderID:Me,isRawShaderMaterial:N.isRawShaderMaterial===!0,glslVersion:N.glslVersion,precision:S,batching:et,batchingColor:et&&Y._colorsTexture!==null,instancing:Oe,instancingColor:Oe&&Y.instanceColor!==null,instancingMorph:Oe&&Y.morphTexture!==null,supportsVertexTextures:_,outputColorSpace:xe===null?s.outputColorSpace:xe.isXRRenderTarget===!0?xe.texture.colorSpace:so,alphaToCoverage:!!N.alphaToCoverage,map:Nt,matcap:gt,envMap:Lt,envMapMode:Lt&&J.mapping,envMapCubeUVHeight:O,aoMap:X,lightMap:sn,bumpMap:pt,normalMap:ft,displacementMap:_&&Ze,emissiveMap:bt,normalMapObjectSpace:ft&&N.normalMapType===N_,normalMapTangentSpace:ft&&N.normalMapType===G0,metalnessMap:be,roughnessMap:L,anisotropy:b,anisotropyMap:Ae,clearcoat:Z,clearcoatMap:Fe,clearcoatNormalMap:lt,clearcoatRoughnessMap:ye,dispersion:pe,iridescence:ge,iridescenceMap:Ce,iridescenceThicknessMap:Xe,sheen:me,sheenColorMap:Je,sheenRoughnessMap:De,specularMap:ct,specularColorMap:Be,specularIntensityMap:ke,transmission:Ve,transmissionMap:H,thicknessMap:Ee,gradientMap:re,opaque:N.transparent===!1&&N.blending===Ks&&N.alphaToCoverage===!1,alphaMap:he,alphaTest:Pe,alphaHash:Ie,combine:N.combine,mapUv:Nt&&w(N.map.channel),aoMapUv:X&&w(N.aoMap.channel),lightMapUv:sn&&w(N.lightMap.channel),bumpMapUv:pt&&w(N.bumpMap.channel),normalMapUv:ft&&w(N.normalMap.channel),displacementMapUv:Ze&&w(N.displacementMap.channel),emissiveMapUv:bt&&w(N.emissiveMap.channel),metalnessMapUv:be&&w(N.metalnessMap.channel),roughnessMapUv:L&&w(N.roughnessMap.channel),anisotropyMapUv:Ae&&w(N.anisotropyMap.channel),clearcoatMapUv:Fe&&w(N.clearcoatMap.channel),clearcoatNormalMapUv:lt&&w(N.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:ye&&w(N.clearcoatRoughnessMap.channel),iridescenceMapUv:Ce&&w(N.iridescenceMap.channel),iridescenceThicknessMapUv:Xe&&w(N.iridescenceThicknessMap.channel),sheenColorMapUv:Je&&w(N.sheenColorMap.channel),sheenRoughnessMapUv:De&&w(N.sheenRoughnessMap.channel),specularMapUv:ct&&w(N.specularMap.channel),specularColorMapUv:Be&&w(N.specularColorMap.channel),specularIntensityMapUv:ke&&w(N.specularIntensityMap.channel),transmissionMapUv:H&&w(N.transmissionMap.channel),thicknessMapUv:Ee&&w(N.thicknessMap.channel),alphaMapUv:he&&w(N.alphaMap.channel),vertexTangents:!!ce.attributes.tangent&&(ft||b),vertexColors:N.vertexColors,vertexAlphas:N.vertexColors===!0&&!!ce.attributes.color&&ce.attributes.color.itemSize===4,pointsUvs:Y.isPoints===!0&&!!ce.attributes.uv&&(Nt||he),fog:!!ee,useFog:N.fog===!0,fogExp2:!!ee&&ee.isFogExp2,flatShading:N.flatShading===!0,sizeAttenuation:N.sizeAttenuation===!0,logarithmicDepthBuffer:x,reverseDepthBuffer:Re,skinning:Y.isSkinnedMesh===!0,morphTargets:ce.morphAttributes.position!==void 0,morphNormals:ce.morphAttributes.normal!==void 0,morphColors:ce.morphAttributes.color!==void 0,morphTargetsCount:z,morphTextureStride:oe,numDirLights:A.directional.length,numPointLights:A.point.length,numSpotLights:A.spot.length,numSpotLightMaps:A.spotLightMap.length,numRectAreaLights:A.rectArea.length,numHemiLights:A.hemi.length,numDirLightShadows:A.directionalShadowMap.length,numPointLightShadows:A.pointShadowMap.length,numSpotLightShadows:A.spotShadowMap.length,numSpotLightShadowsWithMaps:A.numSpotLightShadowsWithMaps,numLightProbes:A.numLightProbes,numClippingPlanes:u.numPlanes,numClipIntersection:u.numIntersection,dithering:N.dithering,shadowMapEnabled:s.shadowMap.enabled&&V.length>0,shadowMapType:s.shadowMap.type,toneMapping:kt,decodeVideoTexture:Nt&&N.map.isVideoTexture===!0&&Pt.getTransfer(N.map.colorSpace)===It,decodeVideoTextureEmissive:bt&&N.emissiveMap.isVideoTexture===!0&&Pt.getTransfer(N.emissiveMap.colorSpace)===It,premultipliedAlpha:N.premultipliedAlpha,doubleSided:N.side===Mn,flipSided:N.side===On,useDepthPacking:N.depthPacking>=0,depthPacking:N.depthPacking||0,index0AttributeName:N.index0AttributeName,extensionClipCullDistance:ut&&N.extensions.clipCullDistance===!0&&r.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(ut&&N.extensions.multiDraw===!0||et)&&r.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:r.has("KHR_parallel_shader_compile"),customProgramCacheKey:N.customProgramCacheKey()};return Qt.vertexUv1s=p.has(1),Qt.vertexUv2s=p.has(2),Qt.vertexUv3s=p.has(3),p.clear(),Qt}function v(N){const A=[];if(N.shaderID?A.push(N.shaderID):(A.push(N.customVertexShaderID),A.push(N.customFragmentShaderID)),N.defines!==void 0)for(const V in N.defines)A.push(V),A.push(N.defines[V]);return N.isRawShaderMaterial===!1&&(P(A,N),D(A,N),A.push(s.outputColorSpace)),A.push(N.customProgramCacheKey),A.join()}function P(N,A){N.push(A.precision),N.push(A.outputColorSpace),N.push(A.envMapMode),N.push(A.envMapCubeUVHeight),N.push(A.mapUv),N.push(A.alphaMapUv),N.push(A.lightMapUv),N.push(A.aoMapUv),N.push(A.bumpMapUv),N.push(A.normalMapUv),N.push(A.displacementMapUv),N.push(A.emissiveMapUv),N.push(A.metalnessMapUv),N.push(A.roughnessMapUv),N.push(A.anisotropyMapUv),N.push(A.clearcoatMapUv),N.push(A.clearcoatNormalMapUv),N.push(A.clearcoatRoughnessMapUv),N.push(A.iridescenceMapUv),N.push(A.iridescenceThicknessMapUv),N.push(A.sheenColorMapUv),N.push(A.sheenRoughnessMapUv),N.push(A.specularMapUv),N.push(A.specularColorMapUv),N.push(A.specularIntensityMapUv),N.push(A.transmissionMapUv),N.push(A.thicknessMapUv),N.push(A.combine),N.push(A.fogExp2),N.push(A.sizeAttenuation),N.push(A.morphTargetsCount),N.push(A.morphAttributeCount),N.push(A.numDirLights),N.push(A.numPointLights),N.push(A.numSpotLights),N.push(A.numSpotLightMaps),N.push(A.numHemiLights),N.push(A.numRectAreaLights),N.push(A.numDirLightShadows),N.push(A.numPointLightShadows),N.push(A.numSpotLightShadows),N.push(A.numSpotLightShadowsWithMaps),N.push(A.numLightProbes),N.push(A.shadowMapType),N.push(A.toneMapping),N.push(A.numClippingPlanes),N.push(A.numClipIntersection),N.push(A.depthPacking)}function D(N,A){d.disableAll(),A.supportsVertexTextures&&d.enable(0),A.instancing&&d.enable(1),A.instancingColor&&d.enable(2),A.instancingMorph&&d.enable(3),A.matcap&&d.enable(4),A.envMap&&d.enable(5),A.normalMapObjectSpace&&d.enable(6),A.normalMapTangentSpace&&d.enable(7),A.clearcoat&&d.enable(8),A.iridescence&&d.enable(9),A.alphaTest&&d.enable(10),A.vertexColors&&d.enable(11),A.vertexAlphas&&d.enable(12),A.vertexUv1s&&d.enable(13),A.vertexUv2s&&d.enable(14),A.vertexUv3s&&d.enable(15),A.vertexTangents&&d.enable(16),A.anisotropy&&d.enable(17),A.alphaHash&&d.enable(18),A.batching&&d.enable(19),A.dispersion&&d.enable(20),A.batchingColor&&d.enable(21),N.push(d.mask),d.disableAll(),A.fog&&d.enable(0),A.useFog&&d.enable(1),A.flatShading&&d.enable(2),A.logarithmicDepthBuffer&&d.enable(3),A.reverseDepthBuffer&&d.enable(4),A.skinning&&d.enable(5),A.morphTargets&&d.enable(6),A.morphNormals&&d.enable(7),A.morphColors&&d.enable(8),A.premultipliedAlpha&&d.enable(9),A.shadowMapEnabled&&d.enable(10),A.doubleSided&&d.enable(11),A.flipSided&&d.enable(12),A.useDepthPacking&&d.enable(13),A.dithering&&d.enable(14),A.transmission&&d.enable(15),A.sheen&&d.enable(16),A.opaque&&d.enable(17),A.pointsUvs&&d.enable(18),A.decodeVideoTexture&&d.enable(19),A.decodeVideoTextureEmissive&&d.enable(20),A.alphaToCoverage&&d.enable(21),N.push(d.mask)}function R(N){const A=E[N.type];let V;if(A){const B=Mi[A];V=My.clone(B.uniforms)}else V=N.uniforms;return V}function F(N,A){let V;for(let B=0,Y=g.length;B<Y;B++){const ee=g[B];if(ee.cacheKey===A){V=ee,++V.usedTimes;break}}return V===void 0&&(V=new ow(s,A,N,l),g.push(V)),V}function I(N){if(--N.usedTimes===0){const A=g.indexOf(N);g[A]=g[g.length-1],g.pop(),N.destroy()}}function k(N){h.remove(N)}function j(){h.dispose()}return{getParameters:y,getProgramCacheKey:v,getUniforms:R,acquireProgram:F,releaseProgram:I,releaseShaderCache:k,programs:g,dispose:j}}function dw(){let s=new WeakMap;function e(u){return s.has(u)}function t(u){let d=s.get(u);return d===void 0&&(d={},s.set(u,d)),d}function r(u){s.delete(u)}function a(u,d,h){s.get(u)[d]=h}function l(){s=new WeakMap}return{has:e,get:t,remove:r,update:a,dispose:l}}function fw(s,e){return s.groupOrder!==e.groupOrder?s.groupOrder-e.groupOrder:s.renderOrder!==e.renderOrder?s.renderOrder-e.renderOrder:s.material.id!==e.material.id?s.material.id-e.material.id:s.z!==e.z?s.z-e.z:s.id-e.id}function m0(s,e){return s.groupOrder!==e.groupOrder?s.groupOrder-e.groupOrder:s.renderOrder!==e.renderOrder?s.renderOrder-e.renderOrder:s.z!==e.z?e.z-s.z:s.id-e.id}function g0(){const s=[];let e=0;const t=[],r=[],a=[];function l(){e=0,t.length=0,r.length=0,a.length=0}function u(x,_,S,E,w,y){let v=s[e];return v===void 0?(v={id:x.id,object:x,geometry:_,material:S,groupOrder:E,renderOrder:x.renderOrder,z:w,group:y},s[e]=v):(v.id=x.id,v.object=x,v.geometry=_,v.material=S,v.groupOrder=E,v.renderOrder=x.renderOrder,v.z=w,v.group=y),e++,v}function d(x,_,S,E,w,y){const v=u(x,_,S,E,w,y);S.transmission>0?r.push(v):S.transparent===!0?a.push(v):t.push(v)}function h(x,_,S,E,w,y){const v=u(x,_,S,E,w,y);S.transmission>0?r.unshift(v):S.transparent===!0?a.unshift(v):t.unshift(v)}function p(x,_){t.length>1&&t.sort(x||fw),r.length>1&&r.sort(_||m0),a.length>1&&a.sort(_||m0)}function g(){for(let x=e,_=s.length;x<_;x++){const S=s[x];if(S.id===null)break;S.id=null,S.object=null,S.geometry=null,S.material=null,S.group=null}}return{opaque:t,transmissive:r,transparent:a,init:l,push:d,unshift:h,finish:g,sort:p}}function hw(){let s=new WeakMap;function e(r,a){const l=s.get(r);let u;return l===void 0?(u=new g0,s.set(r,[u])):a>=l.length?(u=new g0,l.push(u)):u=l[a],u}function t(){s=new WeakMap}return{get:e,dispose:t}}function pw(){const s={};return{get:function(e){if(s[e.id]!==void 0)return s[e.id];let t;switch(e.type){case"DirectionalLight":t={direction:new K,color:new yt};break;case"SpotLight":t={position:new K,direction:new K,color:new yt,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":t={position:new K,color:new yt,distance:0,decay:0};break;case"HemisphereLight":t={direction:new K,skyColor:new yt,groundColor:new yt};break;case"RectAreaLight":t={color:new yt,position:new K,halfWidth:new K,halfHeight:new K};break}return s[e.id]=t,t}}}function mw(){const s={};return{get:function(e){if(s[e.id]!==void 0)return s[e.id];let t;switch(e.type){case"DirectionalLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ke};break;case"SpotLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ke};break;case"PointLight":t={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new Ke,shadowCameraNear:1,shadowCameraFar:1e3};break}return s[e.id]=t,t}}}let gw=0;function vw(s,e){return(e.castShadow?2:0)-(s.castShadow?2:0)+(e.map?1:0)-(s.map?1:0)}function xw(s){const e=new pw,t=mw(),r={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let p=0;p<9;p++)r.probe.push(new K);const a=new K,l=new Vt,u=new Vt;function d(p){let g=0,x=0,_=0;for(let N=0;N<9;N++)r.probe[N].set(0,0,0);let S=0,E=0,w=0,y=0,v=0,P=0,D=0,R=0,F=0,I=0,k=0;p.sort(vw);for(let N=0,A=p.length;N<A;N++){const V=p[N],B=V.color,Y=V.intensity,ee=V.distance,ce=V.shadow&&V.shadow.map?V.shadow.map.texture:null;if(V.isAmbientLight)g+=B.r*Y,x+=B.g*Y,_+=B.b*Y;else if(V.isLightProbe){for(let W=0;W<9;W++)r.probe[W].addScaledVector(V.sh.coefficients[W],Y);k++}else if(V.isDirectionalLight){const W=e.get(V);if(W.color.copy(V.color).multiplyScalar(V.intensity),V.castShadow){const J=V.shadow,O=t.get(V);O.shadowIntensity=J.intensity,O.shadowBias=J.bias,O.shadowNormalBias=J.normalBias,O.shadowRadius=J.radius,O.shadowMapSize=J.mapSize,r.directionalShadow[S]=O,r.directionalShadowMap[S]=ce,r.directionalShadowMatrix[S]=V.shadow.matrix,P++}r.directional[S]=W,S++}else if(V.isSpotLight){const W=e.get(V);W.position.setFromMatrixPosition(V.matrixWorld),W.color.copy(B).multiplyScalar(Y),W.distance=ee,W.coneCos=Math.cos(V.angle),W.penumbraCos=Math.cos(V.angle*(1-V.penumbra)),W.decay=V.decay,r.spot[w]=W;const J=V.shadow;if(V.map&&(r.spotLightMap[F]=V.map,F++,J.updateMatrices(V),V.castShadow&&I++),r.spotLightMatrix[w]=J.matrix,V.castShadow){const O=t.get(V);O.shadowIntensity=J.intensity,O.shadowBias=J.bias,O.shadowNormalBias=J.normalBias,O.shadowRadius=J.radius,O.shadowMapSize=J.mapSize,r.spotShadow[w]=O,r.spotShadowMap[w]=ce,R++}w++}else if(V.isRectAreaLight){const W=e.get(V);W.color.copy(B).multiplyScalar(Y),W.halfWidth.set(V.width*.5,0,0),W.halfHeight.set(0,V.height*.5,0),r.rectArea[y]=W,y++}else if(V.isPointLight){const W=e.get(V);if(W.color.copy(V.color).multiplyScalar(V.intensity),W.distance=V.distance,W.decay=V.decay,V.castShadow){const J=V.shadow,O=t.get(V);O.shadowIntensity=J.intensity,O.shadowBias=J.bias,O.shadowNormalBias=J.normalBias,O.shadowRadius=J.radius,O.shadowMapSize=J.mapSize,O.shadowCameraNear=J.camera.near,O.shadowCameraFar=J.camera.far,r.pointShadow[E]=O,r.pointShadowMap[E]=ce,r.pointShadowMatrix[E]=V.shadow.matrix,D++}r.point[E]=W,E++}else if(V.isHemisphereLight){const W=e.get(V);W.skyColor.copy(V.color).multiplyScalar(Y),W.groundColor.copy(V.groundColor).multiplyScalar(Y),r.hemi[v]=W,v++}}y>0&&(s.has("OES_texture_float_linear")===!0?(r.rectAreaLTC1=Ue.LTC_FLOAT_1,r.rectAreaLTC2=Ue.LTC_FLOAT_2):(r.rectAreaLTC1=Ue.LTC_HALF_1,r.rectAreaLTC2=Ue.LTC_HALF_2)),r.ambient[0]=g,r.ambient[1]=x,r.ambient[2]=_;const j=r.hash;(j.directionalLength!==S||j.pointLength!==E||j.spotLength!==w||j.rectAreaLength!==y||j.hemiLength!==v||j.numDirectionalShadows!==P||j.numPointShadows!==D||j.numSpotShadows!==R||j.numSpotMaps!==F||j.numLightProbes!==k)&&(r.directional.length=S,r.spot.length=w,r.rectArea.length=y,r.point.length=E,r.hemi.length=v,r.directionalShadow.length=P,r.directionalShadowMap.length=P,r.pointShadow.length=D,r.pointShadowMap.length=D,r.spotShadow.length=R,r.spotShadowMap.length=R,r.directionalShadowMatrix.length=P,r.pointShadowMatrix.length=D,r.spotLightMatrix.length=R+F-I,r.spotLightMap.length=F,r.numSpotLightShadowsWithMaps=I,r.numLightProbes=k,j.directionalLength=S,j.pointLength=E,j.spotLength=w,j.rectAreaLength=y,j.hemiLength=v,j.numDirectionalShadows=P,j.numPointShadows=D,j.numSpotShadows=R,j.numSpotMaps=F,j.numLightProbes=k,r.version=gw++)}function h(p,g){let x=0,_=0,S=0,E=0,w=0;const y=g.matrixWorldInverse;for(let v=0,P=p.length;v<P;v++){const D=p[v];if(D.isDirectionalLight){const R=r.directional[x];R.direction.setFromMatrixPosition(D.matrixWorld),a.setFromMatrixPosition(D.target.matrixWorld),R.direction.sub(a),R.direction.transformDirection(y),x++}else if(D.isSpotLight){const R=r.spot[S];R.position.setFromMatrixPosition(D.matrixWorld),R.position.applyMatrix4(y),R.direction.setFromMatrixPosition(D.matrixWorld),a.setFromMatrixPosition(D.target.matrixWorld),R.direction.sub(a),R.direction.transformDirection(y),S++}else if(D.isRectAreaLight){const R=r.rectArea[E];R.position.setFromMatrixPosition(D.matrixWorld),R.position.applyMatrix4(y),u.identity(),l.copy(D.matrixWorld),l.premultiply(y),u.extractRotation(l),R.halfWidth.set(D.width*.5,0,0),R.halfHeight.set(0,D.height*.5,0),R.halfWidth.applyMatrix4(u),R.halfHeight.applyMatrix4(u),E++}else if(D.isPointLight){const R=r.point[_];R.position.setFromMatrixPosition(D.matrixWorld),R.position.applyMatrix4(y),_++}else if(D.isHemisphereLight){const R=r.hemi[w];R.direction.setFromMatrixPosition(D.matrixWorld),R.direction.transformDirection(y),w++}}}return{setup:d,setupView:h,state:r}}function v0(s){const e=new xw(s),t=[],r=[];function a(g){p.camera=g,t.length=0,r.length=0}function l(g){t.push(g)}function u(g){r.push(g)}function d(){e.setup(t)}function h(g){e.setupView(t,g)}const p={lightsArray:t,shadowsArray:r,camera:null,lights:e,transmissionRenderTarget:{}};return{init:a,state:p,setupLights:d,setupLightsView:h,pushLight:l,pushShadow:u}}function _w(s){let e=new WeakMap;function t(a,l=0){const u=e.get(a);let d;return u===void 0?(d=new v0(s),e.set(a,[d])):l>=u.length?(d=new v0(s),u.push(d)):d=u[l],d}function r(){e=new WeakMap}return{get:t,dispose:r}}const yw=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,Sw=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
#include <packing>
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = unpackRGBATo2Half( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ) );
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = unpackRGBAToDepth( texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ) );
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( squared_mean - mean * mean );
	gl_FragColor = pack2HalfToRGBA( vec2( mean, std_dev ) );
}`;function Mw(s,e,t){let r=new Ef;const a=new Ke,l=new Ke,u=new $t,d=new jy({depthPacking:P_}),h=new Wy,p={},g=t.maxTextureSize,x={[Rr]:On,[On]:Rr,[Mn]:Mn},_=new Pr({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new Ke},radius:{value:4}},vertexShader:yw,fragmentShader:Sw}),S=_.clone();S.defines.HORIZONTAL_PASS=1;const E=new Yt;E.setAttribute("position",new wi(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const w=new Tt(E,_),y=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=P0;let v=this.type;this.render=function(I,k,j){if(y.enabled===!1||y.autoUpdate===!1&&y.needsUpdate===!1||I.length===0)return;const N=s.getRenderTarget(),A=s.getActiveCubeFace(),V=s.getActiveMipmapLevel(),B=s.state;B.setBlending(Ar),B.buffers.color.setClear(1,1,1,1),B.buffers.depth.setTest(!0),B.setScissorTest(!1);const Y=v!==Gi&&this.type===Gi,ee=v===Gi&&this.type!==Gi;for(let ce=0,W=I.length;ce<W;ce++){const J=I[ce],O=J.shadow;if(O===void 0){console.warn("THREE.WebGLShadowMap:",J,"has no shadow.");continue}if(O.autoUpdate===!1&&O.needsUpdate===!1)continue;a.copy(O.mapSize);const ae=O.getFrameExtents();if(a.multiply(ae),l.copy(O.mapSize),(a.x>g||a.y>g)&&(a.x>g&&(l.x=Math.floor(g/ae.x),a.x=l.x*ae.x,O.mapSize.x=l.x),a.y>g&&(l.y=Math.floor(g/ae.y),a.y=l.y*ae.y,O.mapSize.y=l.y)),O.map===null||Y===!0||ee===!0){const z=this.type!==Gi?{minFilter:gi,magFilter:gi}:{};O.map!==null&&O.map.dispose(),O.map=new as(a.x,a.y,z),O.map.texture.name=J.name+".shadowMap",O.camera.updateProjectionMatrix()}s.setRenderTarget(O.map),s.clear();const se=O.getViewportCount();for(let z=0;z<se;z++){const oe=O.getViewport(z);u.set(l.x*oe.x,l.y*oe.y,l.x*oe.z,l.y*oe.w),B.viewport(u),O.updateMatrices(J,z),r=O.getFrustum(),R(k,j,O.camera,J,this.type)}O.isPointLightShadow!==!0&&this.type===Gi&&P(O,j),O.needsUpdate=!1}v=this.type,y.needsUpdate=!1,s.setRenderTarget(N,A,V)};function P(I,k){const j=e.update(w);_.defines.VSM_SAMPLES!==I.blurSamples&&(_.defines.VSM_SAMPLES=I.blurSamples,S.defines.VSM_SAMPLES=I.blurSamples,_.needsUpdate=!0,S.needsUpdate=!0),I.mapPass===null&&(I.mapPass=new as(a.x,a.y)),_.uniforms.shadow_pass.value=I.map.texture,_.uniforms.resolution.value=I.mapSize,_.uniforms.radius.value=I.radius,s.setRenderTarget(I.mapPass),s.clear(),s.renderBufferDirect(k,null,j,_,w,null),S.uniforms.shadow_pass.value=I.mapPass.texture,S.uniforms.resolution.value=I.mapSize,S.uniforms.radius.value=I.radius,s.setRenderTarget(I.map),s.clear(),s.renderBufferDirect(k,null,j,S,w,null)}function D(I,k,j,N){let A=null;const V=j.isPointLight===!0?I.customDistanceMaterial:I.customDepthMaterial;if(V!==void 0)A=V;else if(A=j.isPointLight===!0?h:d,s.localClippingEnabled&&k.clipShadows===!0&&Array.isArray(k.clippingPlanes)&&k.clippingPlanes.length!==0||k.displacementMap&&k.displacementScale!==0||k.alphaMap&&k.alphaTest>0||k.map&&k.alphaTest>0){const B=A.uuid,Y=k.uuid;let ee=p[B];ee===void 0&&(ee={},p[B]=ee);let ce=ee[Y];ce===void 0&&(ce=A.clone(),ee[Y]=ce,k.addEventListener("dispose",F)),A=ce}if(A.visible=k.visible,A.wireframe=k.wireframe,N===Gi?A.side=k.shadowSide!==null?k.shadowSide:k.side:A.side=k.shadowSide!==null?k.shadowSide:x[k.side],A.alphaMap=k.alphaMap,A.alphaTest=k.alphaTest,A.map=k.map,A.clipShadows=k.clipShadows,A.clippingPlanes=k.clippingPlanes,A.clipIntersection=k.clipIntersection,A.displacementMap=k.displacementMap,A.displacementScale=k.displacementScale,A.displacementBias=k.displacementBias,A.wireframeLinewidth=k.wireframeLinewidth,A.linewidth=k.linewidth,j.isPointLight===!0&&A.isMeshDistanceMaterial===!0){const B=s.properties.get(A);B.light=j}return A}function R(I,k,j,N,A){if(I.visible===!1)return;if(I.layers.test(k.layers)&&(I.isMesh||I.isLine||I.isPoints)&&(I.castShadow||I.receiveShadow&&A===Gi)&&(!I.frustumCulled||r.intersectsObject(I))){I.modelViewMatrix.multiplyMatrices(j.matrixWorldInverse,I.matrixWorld);const Y=e.update(I),ee=I.material;if(Array.isArray(ee)){const ce=Y.groups;for(let W=0,J=ce.length;W<J;W++){const O=ce[W],ae=ee[O.materialIndex];if(ae&&ae.visible){const se=D(I,ae,N,A);I.onBeforeShadow(s,I,k,j,Y,se,O),s.renderBufferDirect(j,null,Y,se,I,O),I.onAfterShadow(s,I,k,j,Y,se,O)}}}else if(ee.visible){const ce=D(I,ee,N,A);I.onBeforeShadow(s,I,k,j,Y,ce,null),s.renderBufferDirect(j,null,Y,ce,I,null),I.onAfterShadow(s,I,k,j,Y,ce,null)}}const B=I.children;for(let Y=0,ee=B.length;Y<ee;Y++)R(B[Y],k,j,N,A)}function F(I){I.target.removeEventListener("dispose",F);for(const j in p){const N=p[j],A=I.target.uuid;A in N&&(N[A].dispose(),delete N[A])}}}const Ew={[bd]:Ad,[Cd]:Nd,[Rd]:Ld,[eo]:Pd,[Ad]:bd,[Nd]:Cd,[Ld]:Rd,[Pd]:eo};function ww(s,e){function t(){let H=!1;const Ee=new $t;let re=null;const he=new $t(0,0,0,0);return{setMask:function(Pe){re!==Pe&&!H&&(s.colorMask(Pe,Pe,Pe,Pe),re=Pe)},setLocked:function(Pe){H=Pe},setClear:function(Pe,Ie,ut,kt,Qt){Qt===!0&&(Pe*=kt,Ie*=kt,ut*=kt),Ee.set(Pe,Ie,ut,kt),he.equals(Ee)===!1&&(s.clearColor(Pe,Ie,ut,kt),he.copy(Ee))},reset:function(){H=!1,re=null,he.set(-1,0,0,0)}}}function r(){let H=!1,Ee=!1,re=null,he=null,Pe=null;return{setReversed:function(Ie){if(Ee!==Ie){const ut=e.get("EXT_clip_control");Ee?ut.clipControlEXT(ut.LOWER_LEFT_EXT,ut.ZERO_TO_ONE_EXT):ut.clipControlEXT(ut.LOWER_LEFT_EXT,ut.NEGATIVE_ONE_TO_ONE_EXT);const kt=Pe;Pe=null,this.setClear(kt)}Ee=Ie},getReversed:function(){return Ee},setTest:function(Ie){Ie?xe(s.DEPTH_TEST):Re(s.DEPTH_TEST)},setMask:function(Ie){re!==Ie&&!H&&(s.depthMask(Ie),re=Ie)},setFunc:function(Ie){if(Ee&&(Ie=Ew[Ie]),he!==Ie){switch(Ie){case bd:s.depthFunc(s.NEVER);break;case Ad:s.depthFunc(s.ALWAYS);break;case Cd:s.depthFunc(s.LESS);break;case eo:s.depthFunc(s.LEQUAL);break;case Rd:s.depthFunc(s.EQUAL);break;case Pd:s.depthFunc(s.GEQUAL);break;case Nd:s.depthFunc(s.GREATER);break;case Ld:s.depthFunc(s.NOTEQUAL);break;default:s.depthFunc(s.LEQUAL)}he=Ie}},setLocked:function(Ie){H=Ie},setClear:function(Ie){Pe!==Ie&&(Ee&&(Ie=1-Ie),s.clearDepth(Ie),Pe=Ie)},reset:function(){H=!1,re=null,he=null,Pe=null,Ee=!1}}}function a(){let H=!1,Ee=null,re=null,he=null,Pe=null,Ie=null,ut=null,kt=null,Qt=null;return{setTest:function(Et){H||(Et?xe(s.STENCIL_TEST):Re(s.STENCIL_TEST))},setMask:function(Et){Ee!==Et&&!H&&(s.stencilMask(Et),Ee=Et)},setFunc:function(Et,Nn,wn){(re!==Et||he!==Nn||Pe!==wn)&&(s.stencilFunc(Et,Nn,wn),re=Et,he=Nn,Pe=wn)},setOp:function(Et,Nn,wn){(Ie!==Et||ut!==Nn||kt!==wn)&&(s.stencilOp(Et,Nn,wn),Ie=Et,ut=Nn,kt=wn)},setLocked:function(Et){H=Et},setClear:function(Et){Qt!==Et&&(s.clearStencil(Et),Qt=Et)},reset:function(){H=!1,Ee=null,re=null,he=null,Pe=null,Ie=null,ut=null,kt=null,Qt=null}}}const l=new t,u=new r,d=new a,h=new WeakMap,p=new WeakMap;let g={},x={},_=new WeakMap,S=[],E=null,w=!1,y=null,v=null,P=null,D=null,R=null,F=null,I=null,k=new yt(0,0,0),j=0,N=!1,A=null,V=null,B=null,Y=null,ee=null;const ce=s.getParameter(s.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let W=!1,J=0;const O=s.getParameter(s.VERSION);O.indexOf("WebGL")!==-1?(J=parseFloat(/^WebGL (\d)/.exec(O)[1]),W=J>=1):O.indexOf("OpenGL ES")!==-1&&(J=parseFloat(/^OpenGL ES (\d)/.exec(O)[1]),W=J>=2);let ae=null,se={};const z=s.getParameter(s.SCISSOR_BOX),oe=s.getParameter(s.VIEWPORT),Ne=new $t().fromArray(z),ne=new $t().fromArray(oe);function fe(H,Ee,re,he){const Pe=new Uint8Array(4),Ie=s.createTexture();s.bindTexture(H,Ie),s.texParameteri(H,s.TEXTURE_MIN_FILTER,s.NEAREST),s.texParameteri(H,s.TEXTURE_MAG_FILTER,s.NEAREST);for(let ut=0;ut<re;ut++)H===s.TEXTURE_3D||H===s.TEXTURE_2D_ARRAY?s.texImage3D(Ee,0,s.RGBA,1,1,he,0,s.RGBA,s.UNSIGNED_BYTE,Pe):s.texImage2D(Ee+ut,0,s.RGBA,1,1,0,s.RGBA,s.UNSIGNED_BYTE,Pe);return Ie}const Me={};Me[s.TEXTURE_2D]=fe(s.TEXTURE_2D,s.TEXTURE_2D,1),Me[s.TEXTURE_CUBE_MAP]=fe(s.TEXTURE_CUBE_MAP,s.TEXTURE_CUBE_MAP_POSITIVE_X,6),Me[s.TEXTURE_2D_ARRAY]=fe(s.TEXTURE_2D_ARRAY,s.TEXTURE_2D_ARRAY,1,1),Me[s.TEXTURE_3D]=fe(s.TEXTURE_3D,s.TEXTURE_3D,1,1),l.setClear(0,0,0,1),u.setClear(1),d.setClear(0),xe(s.DEPTH_TEST),u.setFunc(eo),pt(!1),ft(dm),xe(s.CULL_FACE),X(Ar);function xe(H){g[H]!==!0&&(s.enable(H),g[H]=!0)}function Re(H){g[H]!==!1&&(s.disable(H),g[H]=!1)}function Oe(H,Ee){return x[H]!==Ee?(s.bindFramebuffer(H,Ee),x[H]=Ee,H===s.DRAW_FRAMEBUFFER&&(x[s.FRAMEBUFFER]=Ee),H===s.FRAMEBUFFER&&(x[s.DRAW_FRAMEBUFFER]=Ee),!0):!1}function et(H,Ee){let re=S,he=!1;if(H){re=_.get(Ee),re===void 0&&(re=[],_.set(Ee,re));const Pe=H.textures;if(re.length!==Pe.length||re[0]!==s.COLOR_ATTACHMENT0){for(let Ie=0,ut=Pe.length;Ie<ut;Ie++)re[Ie]=s.COLOR_ATTACHMENT0+Ie;re.length=Pe.length,he=!0}}else re[0]!==s.BACK&&(re[0]=s.BACK,he=!0);he&&s.drawBuffers(re)}function Nt(H){return E!==H?(s.useProgram(H),E=H,!0):!1}const gt={[ns]:s.FUNC_ADD,[n_]:s.FUNC_SUBTRACT,[i_]:s.FUNC_REVERSE_SUBTRACT};gt[r_]=s.MIN,gt[s_]=s.MAX;const Lt={[o_]:s.ZERO,[a_]:s.ONE,[l_]:s.SRC_COLOR,[wd]:s.SRC_ALPHA,[p_]:s.SRC_ALPHA_SATURATE,[f_]:s.DST_COLOR,[u_]:s.DST_ALPHA,[c_]:s.ONE_MINUS_SRC_COLOR,[Td]:s.ONE_MINUS_SRC_ALPHA,[h_]:s.ONE_MINUS_DST_COLOR,[d_]:s.ONE_MINUS_DST_ALPHA,[m_]:s.CONSTANT_COLOR,[g_]:s.ONE_MINUS_CONSTANT_COLOR,[v_]:s.CONSTANT_ALPHA,[x_]:s.ONE_MINUS_CONSTANT_ALPHA};function X(H,Ee,re,he,Pe,Ie,ut,kt,Qt,Et){if(H===Ar){w===!0&&(Re(s.BLEND),w=!1);return}if(w===!1&&(xe(s.BLEND),w=!0),H!==t_){if(H!==y||Et!==N){if((v!==ns||R!==ns)&&(s.blendEquation(s.FUNC_ADD),v=ns,R=ns),Et)switch(H){case Ks:s.blendFuncSeparate(s.ONE,s.ONE_MINUS_SRC_ALPHA,s.ONE,s.ONE_MINUS_SRC_ALPHA);break;case fm:s.blendFunc(s.ONE,s.ONE);break;case hm:s.blendFuncSeparate(s.ZERO,s.ONE_MINUS_SRC_COLOR,s.ZERO,s.ONE);break;case pm:s.blendFuncSeparate(s.ZERO,s.SRC_COLOR,s.ZERO,s.SRC_ALPHA);break;default:console.error("THREE.WebGLState: Invalid blending: ",H);break}else switch(H){case Ks:s.blendFuncSeparate(s.SRC_ALPHA,s.ONE_MINUS_SRC_ALPHA,s.ONE,s.ONE_MINUS_SRC_ALPHA);break;case fm:s.blendFunc(s.SRC_ALPHA,s.ONE);break;case hm:s.blendFuncSeparate(s.ZERO,s.ONE_MINUS_SRC_COLOR,s.ZERO,s.ONE);break;case pm:s.blendFunc(s.ZERO,s.SRC_COLOR);break;default:console.error("THREE.WebGLState: Invalid blending: ",H);break}P=null,D=null,F=null,I=null,k.set(0,0,0),j=0,y=H,N=Et}return}Pe=Pe||Ee,Ie=Ie||re,ut=ut||he,(Ee!==v||Pe!==R)&&(s.blendEquationSeparate(gt[Ee],gt[Pe]),v=Ee,R=Pe),(re!==P||he!==D||Ie!==F||ut!==I)&&(s.blendFuncSeparate(Lt[re],Lt[he],Lt[Ie],Lt[ut]),P=re,D=he,F=Ie,I=ut),(kt.equals(k)===!1||Qt!==j)&&(s.blendColor(kt.r,kt.g,kt.b,Qt),k.copy(kt),j=Qt),y=H,N=!1}function sn(H,Ee){H.side===Mn?Re(s.CULL_FACE):xe(s.CULL_FACE);let re=H.side===On;Ee&&(re=!re),pt(re),H.blending===Ks&&H.transparent===!1?X(Ar):X(H.blending,H.blendEquation,H.blendSrc,H.blendDst,H.blendEquationAlpha,H.blendSrcAlpha,H.blendDstAlpha,H.blendColor,H.blendAlpha,H.premultipliedAlpha),u.setFunc(H.depthFunc),u.setTest(H.depthTest),u.setMask(H.depthWrite),l.setMask(H.colorWrite);const he=H.stencilWrite;d.setTest(he),he&&(d.setMask(H.stencilWriteMask),d.setFunc(H.stencilFunc,H.stencilRef,H.stencilFuncMask),d.setOp(H.stencilFail,H.stencilZFail,H.stencilZPass)),bt(H.polygonOffset,H.polygonOffsetFactor,H.polygonOffsetUnits),H.alphaToCoverage===!0?xe(s.SAMPLE_ALPHA_TO_COVERAGE):Re(s.SAMPLE_ALPHA_TO_COVERAGE)}function pt(H){A!==H&&(H?s.frontFace(s.CW):s.frontFace(s.CCW),A=H)}function ft(H){H!==Jx?(xe(s.CULL_FACE),H!==V&&(H===dm?s.cullFace(s.BACK):H===Qx?s.cullFace(s.FRONT):s.cullFace(s.FRONT_AND_BACK))):Re(s.CULL_FACE),V=H}function Ze(H){H!==B&&(W&&s.lineWidth(H),B=H)}function bt(H,Ee,re){H?(xe(s.POLYGON_OFFSET_FILL),(Y!==Ee||ee!==re)&&(s.polygonOffset(Ee,re),Y=Ee,ee=re)):Re(s.POLYGON_OFFSET_FILL)}function be(H){H?xe(s.SCISSOR_TEST):Re(s.SCISSOR_TEST)}function L(H){H===void 0&&(H=s.TEXTURE0+ce-1),ae!==H&&(s.activeTexture(H),ae=H)}function b(H,Ee,re){re===void 0&&(ae===null?re=s.TEXTURE0+ce-1:re=ae);let he=se[re];he===void 0&&(he={type:void 0,texture:void 0},se[re]=he),(he.type!==H||he.texture!==Ee)&&(ae!==re&&(s.activeTexture(re),ae=re),s.bindTexture(H,Ee||Me[H]),he.type=H,he.texture=Ee)}function Z(){const H=se[ae];H!==void 0&&H.type!==void 0&&(s.bindTexture(H.type,null),H.type=void 0,H.texture=void 0)}function pe(){try{s.compressedTexImage2D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function ge(){try{s.compressedTexImage3D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function me(){try{s.texSubImage2D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function Ve(){try{s.texSubImage3D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function Ae(){try{s.compressedTexSubImage2D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function Fe(){try{s.compressedTexSubImage3D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function lt(){try{s.texStorage2D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function ye(){try{s.texStorage3D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function Ce(){try{s.texImage2D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function Xe(){try{s.texImage3D.apply(s,arguments)}catch(H){console.error("THREE.WebGLState:",H)}}function Je(H){Ne.equals(H)===!1&&(s.scissor(H.x,H.y,H.z,H.w),Ne.copy(H))}function De(H){ne.equals(H)===!1&&(s.viewport(H.x,H.y,H.z,H.w),ne.copy(H))}function ct(H,Ee){let re=p.get(Ee);re===void 0&&(re=new WeakMap,p.set(Ee,re));let he=re.get(H);he===void 0&&(he=s.getUniformBlockIndex(Ee,H.name),re.set(H,he))}function Be(H,Ee){const he=p.get(Ee).get(H);h.get(Ee)!==he&&(s.uniformBlockBinding(Ee,he,H.__bindingPointIndex),h.set(Ee,he))}function ke(){s.disable(s.BLEND),s.disable(s.CULL_FACE),s.disable(s.DEPTH_TEST),s.disable(s.POLYGON_OFFSET_FILL),s.disable(s.SCISSOR_TEST),s.disable(s.STENCIL_TEST),s.disable(s.SAMPLE_ALPHA_TO_COVERAGE),s.blendEquation(s.FUNC_ADD),s.blendFunc(s.ONE,s.ZERO),s.blendFuncSeparate(s.ONE,s.ZERO,s.ONE,s.ZERO),s.blendColor(0,0,0,0),s.colorMask(!0,!0,!0,!0),s.clearColor(0,0,0,0),s.depthMask(!0),s.depthFunc(s.LESS),u.setReversed(!1),s.clearDepth(1),s.stencilMask(4294967295),s.stencilFunc(s.ALWAYS,0,4294967295),s.stencilOp(s.KEEP,s.KEEP,s.KEEP),s.clearStencil(0),s.cullFace(s.BACK),s.frontFace(s.CCW),s.polygonOffset(0,0),s.activeTexture(s.TEXTURE0),s.bindFramebuffer(s.FRAMEBUFFER,null),s.bindFramebuffer(s.DRAW_FRAMEBUFFER,null),s.bindFramebuffer(s.READ_FRAMEBUFFER,null),s.useProgram(null),s.lineWidth(1),s.scissor(0,0,s.canvas.width,s.canvas.height),s.viewport(0,0,s.canvas.width,s.canvas.height),g={},ae=null,se={},x={},_=new WeakMap,S=[],E=null,w=!1,y=null,v=null,P=null,D=null,R=null,F=null,I=null,k=new yt(0,0,0),j=0,N=!1,A=null,V=null,B=null,Y=null,ee=null,Ne.set(0,0,s.canvas.width,s.canvas.height),ne.set(0,0,s.canvas.width,s.canvas.height),l.reset(),u.reset(),d.reset()}return{buffers:{color:l,depth:u,stencil:d},enable:xe,disable:Re,bindFramebuffer:Oe,drawBuffers:et,useProgram:Nt,setBlending:X,setMaterial:sn,setFlipSided:pt,setCullFace:ft,setLineWidth:Ze,setPolygonOffset:bt,setScissorTest:be,activeTexture:L,bindTexture:b,unbindTexture:Z,compressedTexImage2D:pe,compressedTexImage3D:ge,texImage2D:Ce,texImage3D:Xe,updateUBOMapping:ct,uniformBlockBinding:Be,texStorage2D:lt,texStorage3D:ye,texSubImage2D:me,texSubImage3D:Ve,compressedTexSubImage2D:Ae,compressedTexSubImage3D:Fe,scissor:Je,viewport:De,reset:ke}}function Tw(s,e,t,r,a,l,u){const d=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,h=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),p=new Ke,g=new WeakMap;let x;const _=new WeakMap;let S=!1;try{S=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function E(L,b){return S?new OffscreenCanvas(L,b):Kl("canvas")}function w(L,b,Z){let pe=1;const ge=be(L);if((ge.width>Z||ge.height>Z)&&(pe=Z/Math.max(ge.width,ge.height)),pe<1)if(typeof HTMLImageElement<"u"&&L instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&L instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&L instanceof ImageBitmap||typeof VideoFrame<"u"&&L instanceof VideoFrame){const me=Math.floor(pe*ge.width),Ve=Math.floor(pe*ge.height);x===void 0&&(x=E(me,Ve));const Ae=b?E(me,Ve):x;return Ae.width=me,Ae.height=Ve,Ae.getContext("2d").drawImage(L,0,0,me,Ve),console.warn("THREE.WebGLRenderer: Texture has been resized from ("+ge.width+"x"+ge.height+") to ("+me+"x"+Ve+")."),Ae}else return"data"in L&&console.warn("THREE.WebGLRenderer: Image in DataTexture is too big ("+ge.width+"x"+ge.height+")."),L;return L}function y(L){return L.generateMipmaps}function v(L){s.generateMipmap(L)}function P(L){return L.isWebGLCubeRenderTarget?s.TEXTURE_CUBE_MAP:L.isWebGL3DRenderTarget?s.TEXTURE_3D:L.isWebGLArrayRenderTarget||L.isCompressedArrayTexture?s.TEXTURE_2D_ARRAY:s.TEXTURE_2D}function D(L,b,Z,pe,ge=!1){if(L!==null){if(s[L]!==void 0)return s[L];console.warn("THREE.WebGLRenderer: Attempt to use non-existing WebGL internal format '"+L+"'")}let me=b;if(b===s.RED&&(Z===s.FLOAT&&(me=s.R32F),Z===s.HALF_FLOAT&&(me=s.R16F),Z===s.UNSIGNED_BYTE&&(me=s.R8)),b===s.RED_INTEGER&&(Z===s.UNSIGNED_BYTE&&(me=s.R8UI),Z===s.UNSIGNED_SHORT&&(me=s.R16UI),Z===s.UNSIGNED_INT&&(me=s.R32UI),Z===s.BYTE&&(me=s.R8I),Z===s.SHORT&&(me=s.R16I),Z===s.INT&&(me=s.R32I)),b===s.RG&&(Z===s.FLOAT&&(me=s.RG32F),Z===s.HALF_FLOAT&&(me=s.RG16F),Z===s.UNSIGNED_BYTE&&(me=s.RG8)),b===s.RG_INTEGER&&(Z===s.UNSIGNED_BYTE&&(me=s.RG8UI),Z===s.UNSIGNED_SHORT&&(me=s.RG16UI),Z===s.UNSIGNED_INT&&(me=s.RG32UI),Z===s.BYTE&&(me=s.RG8I),Z===s.SHORT&&(me=s.RG16I),Z===s.INT&&(me=s.RG32I)),b===s.RGB_INTEGER&&(Z===s.UNSIGNED_BYTE&&(me=s.RGB8UI),Z===s.UNSIGNED_SHORT&&(me=s.RGB16UI),Z===s.UNSIGNED_INT&&(me=s.RGB32UI),Z===s.BYTE&&(me=s.RGB8I),Z===s.SHORT&&(me=s.RGB16I),Z===s.INT&&(me=s.RGB32I)),b===s.RGBA_INTEGER&&(Z===s.UNSIGNED_BYTE&&(me=s.RGBA8UI),Z===s.UNSIGNED_SHORT&&(me=s.RGBA16UI),Z===s.UNSIGNED_INT&&(me=s.RGBA32UI),Z===s.BYTE&&(me=s.RGBA8I),Z===s.SHORT&&(me=s.RGBA16I),Z===s.INT&&(me=s.RGBA32I)),b===s.RGB&&Z===s.UNSIGNED_INT_5_9_9_9_REV&&(me=s.RGB9_E5),b===s.RGBA){const Ve=ge?$l:Pt.getTransfer(pe);Z===s.FLOAT&&(me=s.RGBA32F),Z===s.HALF_FLOAT&&(me=s.RGBA16F),Z===s.UNSIGNED_BYTE&&(me=Ve===It?s.SRGB8_ALPHA8:s.RGBA8),Z===s.UNSIGNED_SHORT_4_4_4_4&&(me=s.RGBA4),Z===s.UNSIGNED_SHORT_5_5_5_1&&(me=s.RGB5_A1)}return(me===s.R16F||me===s.R32F||me===s.RG16F||me===s.RG32F||me===s.RGBA16F||me===s.RGBA32F)&&e.get("EXT_color_buffer_float"),me}function R(L,b){let Z;return L?b===null||b===os||b===io?Z=s.DEPTH24_STENCIL8:b===Wi?Z=s.DEPTH32F_STENCIL8:b===ea&&(Z=s.DEPTH24_STENCIL8,console.warn("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):b===null||b===os||b===io?Z=s.DEPTH_COMPONENT24:b===Wi?Z=s.DEPTH_COMPONENT32F:b===ea&&(Z=s.DEPTH_COMPONENT16),Z}function F(L,b){return y(L)===!0||L.isFramebufferTexture&&L.minFilter!==gi&&L.minFilter!==Ei?Math.log2(Math.max(b.width,b.height))+1:L.mipmaps!==void 0&&L.mipmaps.length>0?L.mipmaps.length:L.isCompressedTexture&&Array.isArray(L.image)?b.mipmaps.length:1}function I(L){const b=L.target;b.removeEventListener("dispose",I),j(b),b.isVideoTexture&&g.delete(b)}function k(L){const b=L.target;b.removeEventListener("dispose",k),A(b)}function j(L){const b=r.get(L);if(b.__webglInit===void 0)return;const Z=L.source,pe=_.get(Z);if(pe){const ge=pe[b.__cacheKey];ge.usedTimes--,ge.usedTimes===0&&N(L),Object.keys(pe).length===0&&_.delete(Z)}r.remove(L)}function N(L){const b=r.get(L);s.deleteTexture(b.__webglTexture);const Z=L.source,pe=_.get(Z);delete pe[b.__cacheKey],u.memory.textures--}function A(L){const b=r.get(L);if(L.depthTexture&&(L.depthTexture.dispose(),r.remove(L.depthTexture)),L.isWebGLCubeRenderTarget)for(let pe=0;pe<6;pe++){if(Array.isArray(b.__webglFramebuffer[pe]))for(let ge=0;ge<b.__webglFramebuffer[pe].length;ge++)s.deleteFramebuffer(b.__webglFramebuffer[pe][ge]);else s.deleteFramebuffer(b.__webglFramebuffer[pe]);b.__webglDepthbuffer&&s.deleteRenderbuffer(b.__webglDepthbuffer[pe])}else{if(Array.isArray(b.__webglFramebuffer))for(let pe=0;pe<b.__webglFramebuffer.length;pe++)s.deleteFramebuffer(b.__webglFramebuffer[pe]);else s.deleteFramebuffer(b.__webglFramebuffer);if(b.__webglDepthbuffer&&s.deleteRenderbuffer(b.__webglDepthbuffer),b.__webglMultisampledFramebuffer&&s.deleteFramebuffer(b.__webglMultisampledFramebuffer),b.__webglColorRenderbuffer)for(let pe=0;pe<b.__webglColorRenderbuffer.length;pe++)b.__webglColorRenderbuffer[pe]&&s.deleteRenderbuffer(b.__webglColorRenderbuffer[pe]);b.__webglDepthRenderbuffer&&s.deleteRenderbuffer(b.__webglDepthRenderbuffer)}const Z=L.textures;for(let pe=0,ge=Z.length;pe<ge;pe++){const me=r.get(Z[pe]);me.__webglTexture&&(s.deleteTexture(me.__webglTexture),u.memory.textures--),r.remove(Z[pe])}r.remove(L)}let V=0;function B(){V=0}function Y(){const L=V;return L>=a.maxTextures&&console.warn("THREE.WebGLTextures: Trying to use "+L+" texture units while this GPU supports only "+a.maxTextures),V+=1,L}function ee(L){const b=[];return b.push(L.wrapS),b.push(L.wrapT),b.push(L.wrapR||0),b.push(L.magFilter),b.push(L.minFilter),b.push(L.anisotropy),b.push(L.internalFormat),b.push(L.format),b.push(L.type),b.push(L.generateMipmaps),b.push(L.premultiplyAlpha),b.push(L.flipY),b.push(L.unpackAlignment),b.push(L.colorSpace),b.join()}function ce(L,b){const Z=r.get(L);if(L.isVideoTexture&&Ze(L),L.isRenderTargetTexture===!1&&L.version>0&&Z.__version!==L.version){const pe=L.image;if(pe===null)console.warn("THREE.WebGLRenderer: Texture marked for update but no image data found.");else if(pe.complete===!1)console.warn("THREE.WebGLRenderer: Texture marked for update but image is incomplete");else{ne(Z,L,b);return}}t.bindTexture(s.TEXTURE_2D,Z.__webglTexture,s.TEXTURE0+b)}function W(L,b){const Z=r.get(L);if(L.version>0&&Z.__version!==L.version){ne(Z,L,b);return}t.bindTexture(s.TEXTURE_2D_ARRAY,Z.__webglTexture,s.TEXTURE0+b)}function J(L,b){const Z=r.get(L);if(L.version>0&&Z.__version!==L.version){ne(Z,L,b);return}t.bindTexture(s.TEXTURE_3D,Z.__webglTexture,s.TEXTURE0+b)}function O(L,b){const Z=r.get(L);if(L.version>0&&Z.__version!==L.version){fe(Z,L,b);return}t.bindTexture(s.TEXTURE_CUBE_MAP,Z.__webglTexture,s.TEXTURE0+b)}const ae={[Ud]:s.REPEAT,[rs]:s.CLAMP_TO_EDGE,[Fd]:s.MIRRORED_REPEAT},se={[gi]:s.NEAREST,[C_]:s.NEAREST_MIPMAP_NEAREST,[fl]:s.NEAREST_MIPMAP_LINEAR,[Ei]:s.LINEAR,[Hu]:s.LINEAR_MIPMAP_NEAREST,[ss]:s.LINEAR_MIPMAP_LINEAR},z={[L_]:s.NEVER,[O_]:s.ALWAYS,[D_]:s.LESS,[j0]:s.LEQUAL,[I_]:s.EQUAL,[k_]:s.GEQUAL,[U_]:s.GREATER,[F_]:s.NOTEQUAL};function oe(L,b){if(b.type===Wi&&e.has("OES_texture_float_linear")===!1&&(b.magFilter===Ei||b.magFilter===Hu||b.magFilter===fl||b.magFilter===ss||b.minFilter===Ei||b.minFilter===Hu||b.minFilter===fl||b.minFilter===ss)&&console.warn("THREE.WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),s.texParameteri(L,s.TEXTURE_WRAP_S,ae[b.wrapS]),s.texParameteri(L,s.TEXTURE_WRAP_T,ae[b.wrapT]),(L===s.TEXTURE_3D||L===s.TEXTURE_2D_ARRAY)&&s.texParameteri(L,s.TEXTURE_WRAP_R,ae[b.wrapR]),s.texParameteri(L,s.TEXTURE_MAG_FILTER,se[b.magFilter]),s.texParameteri(L,s.TEXTURE_MIN_FILTER,se[b.minFilter]),b.compareFunction&&(s.texParameteri(L,s.TEXTURE_COMPARE_MODE,s.COMPARE_REF_TO_TEXTURE),s.texParameteri(L,s.TEXTURE_COMPARE_FUNC,z[b.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(b.magFilter===gi||b.minFilter!==fl&&b.minFilter!==ss||b.type===Wi&&e.has("OES_texture_float_linear")===!1)return;if(b.anisotropy>1||r.get(b).__currentAnisotropy){const Z=e.get("EXT_texture_filter_anisotropic");s.texParameterf(L,Z.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(b.anisotropy,a.getMaxAnisotropy())),r.get(b).__currentAnisotropy=b.anisotropy}}}function Ne(L,b){let Z=!1;L.__webglInit===void 0&&(L.__webglInit=!0,b.addEventListener("dispose",I));const pe=b.source;let ge=_.get(pe);ge===void 0&&(ge={},_.set(pe,ge));const me=ee(b);if(me!==L.__cacheKey){ge[me]===void 0&&(ge[me]={texture:s.createTexture(),usedTimes:0},u.memory.textures++,Z=!0),ge[me].usedTimes++;const Ve=ge[L.__cacheKey];Ve!==void 0&&(ge[L.__cacheKey].usedTimes--,Ve.usedTimes===0&&N(b)),L.__cacheKey=me,L.__webglTexture=ge[me].texture}return Z}function ne(L,b,Z){let pe=s.TEXTURE_2D;(b.isDataArrayTexture||b.isCompressedArrayTexture)&&(pe=s.TEXTURE_2D_ARRAY),b.isData3DTexture&&(pe=s.TEXTURE_3D);const ge=Ne(L,b),me=b.source;t.bindTexture(pe,L.__webglTexture,s.TEXTURE0+Z);const Ve=r.get(me);if(me.version!==Ve.__version||ge===!0){t.activeTexture(s.TEXTURE0+Z);const Ae=Pt.getPrimaries(Pt.workingColorSpace),Fe=b.colorSpace===br?null:Pt.getPrimaries(b.colorSpace),lt=b.colorSpace===br||Ae===Fe?s.NONE:s.BROWSER_DEFAULT_WEBGL;s.pixelStorei(s.UNPACK_FLIP_Y_WEBGL,b.flipY),s.pixelStorei(s.UNPACK_PREMULTIPLY_ALPHA_WEBGL,b.premultiplyAlpha),s.pixelStorei(s.UNPACK_ALIGNMENT,b.unpackAlignment),s.pixelStorei(s.UNPACK_COLORSPACE_CONVERSION_WEBGL,lt);let ye=w(b.image,!1,a.maxTextureSize);ye=bt(b,ye);const Ce=l.convert(b.format,b.colorSpace),Xe=l.convert(b.type);let Je=D(b.internalFormat,Ce,Xe,b.colorSpace,b.isVideoTexture);oe(pe,b);let De;const ct=b.mipmaps,Be=b.isVideoTexture!==!0,ke=Ve.__version===void 0||ge===!0,H=me.dataReady,Ee=F(b,ye);if(b.isDepthTexture)Je=R(b.format===ro,b.type),ke&&(Be?t.texStorage2D(s.TEXTURE_2D,1,Je,ye.width,ye.height):t.texImage2D(s.TEXTURE_2D,0,Je,ye.width,ye.height,0,Ce,Xe,null));else if(b.isDataTexture)if(ct.length>0){Be&&ke&&t.texStorage2D(s.TEXTURE_2D,Ee,Je,ct[0].width,ct[0].height);for(let re=0,he=ct.length;re<he;re++)De=ct[re],Be?H&&t.texSubImage2D(s.TEXTURE_2D,re,0,0,De.width,De.height,Ce,Xe,De.data):t.texImage2D(s.TEXTURE_2D,re,Je,De.width,De.height,0,Ce,Xe,De.data);b.generateMipmaps=!1}else Be?(ke&&t.texStorage2D(s.TEXTURE_2D,Ee,Je,ye.width,ye.height),H&&t.texSubImage2D(s.TEXTURE_2D,0,0,0,ye.width,ye.height,Ce,Xe,ye.data)):t.texImage2D(s.TEXTURE_2D,0,Je,ye.width,ye.height,0,Ce,Xe,ye.data);else if(b.isCompressedTexture)if(b.isCompressedArrayTexture){Be&&ke&&t.texStorage3D(s.TEXTURE_2D_ARRAY,Ee,Je,ct[0].width,ct[0].height,ye.depth);for(let re=0,he=ct.length;re<he;re++)if(De=ct[re],b.format!==pi)if(Ce!==null)if(Be){if(H)if(b.layerUpdates.size>0){const Pe=Ym(De.width,De.height,b.format,b.type);for(const Ie of b.layerUpdates){const ut=De.data.subarray(Ie*Pe/De.data.BYTES_PER_ELEMENT,(Ie+1)*Pe/De.data.BYTES_PER_ELEMENT);t.compressedTexSubImage3D(s.TEXTURE_2D_ARRAY,re,0,0,Ie,De.width,De.height,1,Ce,ut)}b.clearLayerUpdates()}else t.compressedTexSubImage3D(s.TEXTURE_2D_ARRAY,re,0,0,0,De.width,De.height,ye.depth,Ce,De.data)}else t.compressedTexImage3D(s.TEXTURE_2D_ARRAY,re,Je,De.width,De.height,ye.depth,0,De.data,0,0);else console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else Be?H&&t.texSubImage3D(s.TEXTURE_2D_ARRAY,re,0,0,0,De.width,De.height,ye.depth,Ce,Xe,De.data):t.texImage3D(s.TEXTURE_2D_ARRAY,re,Je,De.width,De.height,ye.depth,0,Ce,Xe,De.data)}else{Be&&ke&&t.texStorage2D(s.TEXTURE_2D,Ee,Je,ct[0].width,ct[0].height);for(let re=0,he=ct.length;re<he;re++)De=ct[re],b.format!==pi?Ce!==null?Be?H&&t.compressedTexSubImage2D(s.TEXTURE_2D,re,0,0,De.width,De.height,Ce,De.data):t.compressedTexImage2D(s.TEXTURE_2D,re,Je,De.width,De.height,0,De.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):Be?H&&t.texSubImage2D(s.TEXTURE_2D,re,0,0,De.width,De.height,Ce,Xe,De.data):t.texImage2D(s.TEXTURE_2D,re,Je,De.width,De.height,0,Ce,Xe,De.data)}else if(b.isDataArrayTexture)if(Be){if(ke&&t.texStorage3D(s.TEXTURE_2D_ARRAY,Ee,Je,ye.width,ye.height,ye.depth),H)if(b.layerUpdates.size>0){const re=Ym(ye.width,ye.height,b.format,b.type);for(const he of b.layerUpdates){const Pe=ye.data.subarray(he*re/ye.data.BYTES_PER_ELEMENT,(he+1)*re/ye.data.BYTES_PER_ELEMENT);t.texSubImage3D(s.TEXTURE_2D_ARRAY,0,0,0,he,ye.width,ye.height,1,Ce,Xe,Pe)}b.clearLayerUpdates()}else t.texSubImage3D(s.TEXTURE_2D_ARRAY,0,0,0,0,ye.width,ye.height,ye.depth,Ce,Xe,ye.data)}else t.texImage3D(s.TEXTURE_2D_ARRAY,0,Je,ye.width,ye.height,ye.depth,0,Ce,Xe,ye.data);else if(b.isData3DTexture)Be?(ke&&t.texStorage3D(s.TEXTURE_3D,Ee,Je,ye.width,ye.height,ye.depth),H&&t.texSubImage3D(s.TEXTURE_3D,0,0,0,0,ye.width,ye.height,ye.depth,Ce,Xe,ye.data)):t.texImage3D(s.TEXTURE_3D,0,Je,ye.width,ye.height,ye.depth,0,Ce,Xe,ye.data);else if(b.isFramebufferTexture){if(ke)if(Be)t.texStorage2D(s.TEXTURE_2D,Ee,Je,ye.width,ye.height);else{let re=ye.width,he=ye.height;for(let Pe=0;Pe<Ee;Pe++)t.texImage2D(s.TEXTURE_2D,Pe,Je,re,he,0,Ce,Xe,null),re>>=1,he>>=1}}else if(ct.length>0){if(Be&&ke){const re=be(ct[0]);t.texStorage2D(s.TEXTURE_2D,Ee,Je,re.width,re.height)}for(let re=0,he=ct.length;re<he;re++)De=ct[re],Be?H&&t.texSubImage2D(s.TEXTURE_2D,re,0,0,Ce,Xe,De):t.texImage2D(s.TEXTURE_2D,re,Je,Ce,Xe,De);b.generateMipmaps=!1}else if(Be){if(ke){const re=be(ye);t.texStorage2D(s.TEXTURE_2D,Ee,Je,re.width,re.height)}H&&t.texSubImage2D(s.TEXTURE_2D,0,0,0,Ce,Xe,ye)}else t.texImage2D(s.TEXTURE_2D,0,Je,Ce,Xe,ye);y(b)&&v(pe),Ve.__version=me.version,b.onUpdate&&b.onUpdate(b)}L.__version=b.version}function fe(L,b,Z){if(b.image.length!==6)return;const pe=Ne(L,b),ge=b.source;t.bindTexture(s.TEXTURE_CUBE_MAP,L.__webglTexture,s.TEXTURE0+Z);const me=r.get(ge);if(ge.version!==me.__version||pe===!0){t.activeTexture(s.TEXTURE0+Z);const Ve=Pt.getPrimaries(Pt.workingColorSpace),Ae=b.colorSpace===br?null:Pt.getPrimaries(b.colorSpace),Fe=b.colorSpace===br||Ve===Ae?s.NONE:s.BROWSER_DEFAULT_WEBGL;s.pixelStorei(s.UNPACK_FLIP_Y_WEBGL,b.flipY),s.pixelStorei(s.UNPACK_PREMULTIPLY_ALPHA_WEBGL,b.premultiplyAlpha),s.pixelStorei(s.UNPACK_ALIGNMENT,b.unpackAlignment),s.pixelStorei(s.UNPACK_COLORSPACE_CONVERSION_WEBGL,Fe);const lt=b.isCompressedTexture||b.image[0].isCompressedTexture,ye=b.image[0]&&b.image[0].isDataTexture,Ce=[];for(let he=0;he<6;he++)!lt&&!ye?Ce[he]=w(b.image[he],!0,a.maxCubemapSize):Ce[he]=ye?b.image[he].image:b.image[he],Ce[he]=bt(b,Ce[he]);const Xe=Ce[0],Je=l.convert(b.format,b.colorSpace),De=l.convert(b.type),ct=D(b.internalFormat,Je,De,b.colorSpace),Be=b.isVideoTexture!==!0,ke=me.__version===void 0||pe===!0,H=ge.dataReady;let Ee=F(b,Xe);oe(s.TEXTURE_CUBE_MAP,b);let re;if(lt){Be&&ke&&t.texStorage2D(s.TEXTURE_CUBE_MAP,Ee,ct,Xe.width,Xe.height);for(let he=0;he<6;he++){re=Ce[he].mipmaps;for(let Pe=0;Pe<re.length;Pe++){const Ie=re[Pe];b.format!==pi?Je!==null?Be?H&&t.compressedTexSubImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe,0,0,Ie.width,Ie.height,Je,Ie.data):t.compressedTexImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe,ct,Ie.width,Ie.height,0,Ie.data):console.warn("THREE.WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):Be?H&&t.texSubImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe,0,0,Ie.width,Ie.height,Je,De,Ie.data):t.texImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe,ct,Ie.width,Ie.height,0,Je,De,Ie.data)}}}else{if(re=b.mipmaps,Be&&ke){re.length>0&&Ee++;const he=be(Ce[0]);t.texStorage2D(s.TEXTURE_CUBE_MAP,Ee,ct,he.width,he.height)}for(let he=0;he<6;he++)if(ye){Be?H&&t.texSubImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,0,0,0,Ce[he].width,Ce[he].height,Je,De,Ce[he].data):t.texImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,0,ct,Ce[he].width,Ce[he].height,0,Je,De,Ce[he].data);for(let Pe=0;Pe<re.length;Pe++){const ut=re[Pe].image[he].image;Be?H&&t.texSubImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe+1,0,0,ut.width,ut.height,Je,De,ut.data):t.texImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe+1,ct,ut.width,ut.height,0,Je,De,ut.data)}}else{Be?H&&t.texSubImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,0,0,0,Je,De,Ce[he]):t.texImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,0,ct,Je,De,Ce[he]);for(let Pe=0;Pe<re.length;Pe++){const Ie=re[Pe];Be?H&&t.texSubImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe+1,0,0,Je,De,Ie.image[he]):t.texImage2D(s.TEXTURE_CUBE_MAP_POSITIVE_X+he,Pe+1,ct,Je,De,Ie.image[he])}}}y(b)&&v(s.TEXTURE_CUBE_MAP),me.__version=ge.version,b.onUpdate&&b.onUpdate(b)}L.__version=b.version}function Me(L,b,Z,pe,ge,me){const Ve=l.convert(Z.format,Z.colorSpace),Ae=l.convert(Z.type),Fe=D(Z.internalFormat,Ve,Ae,Z.colorSpace),lt=r.get(b),ye=r.get(Z);if(ye.__renderTarget=b,!lt.__hasExternalTextures){const Ce=Math.max(1,b.width>>me),Xe=Math.max(1,b.height>>me);ge===s.TEXTURE_3D||ge===s.TEXTURE_2D_ARRAY?t.texImage3D(ge,me,Fe,Ce,Xe,b.depth,0,Ve,Ae,null):t.texImage2D(ge,me,Fe,Ce,Xe,0,Ve,Ae,null)}t.bindFramebuffer(s.FRAMEBUFFER,L),ft(b)?d.framebufferTexture2DMultisampleEXT(s.FRAMEBUFFER,pe,ge,ye.__webglTexture,0,pt(b)):(ge===s.TEXTURE_2D||ge>=s.TEXTURE_CUBE_MAP_POSITIVE_X&&ge<=s.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&s.framebufferTexture2D(s.FRAMEBUFFER,pe,ge,ye.__webglTexture,me),t.bindFramebuffer(s.FRAMEBUFFER,null)}function xe(L,b,Z){if(s.bindRenderbuffer(s.RENDERBUFFER,L),b.depthBuffer){const pe=b.depthTexture,ge=pe&&pe.isDepthTexture?pe.type:null,me=R(b.stencilBuffer,ge),Ve=b.stencilBuffer?s.DEPTH_STENCIL_ATTACHMENT:s.DEPTH_ATTACHMENT,Ae=pt(b);ft(b)?d.renderbufferStorageMultisampleEXT(s.RENDERBUFFER,Ae,me,b.width,b.height):Z?s.renderbufferStorageMultisample(s.RENDERBUFFER,Ae,me,b.width,b.height):s.renderbufferStorage(s.RENDERBUFFER,me,b.width,b.height),s.framebufferRenderbuffer(s.FRAMEBUFFER,Ve,s.RENDERBUFFER,L)}else{const pe=b.textures;for(let ge=0;ge<pe.length;ge++){const me=pe[ge],Ve=l.convert(me.format,me.colorSpace),Ae=l.convert(me.type),Fe=D(me.internalFormat,Ve,Ae,me.colorSpace),lt=pt(b);Z&&ft(b)===!1?s.renderbufferStorageMultisample(s.RENDERBUFFER,lt,Fe,b.width,b.height):ft(b)?d.renderbufferStorageMultisampleEXT(s.RENDERBUFFER,lt,Fe,b.width,b.height):s.renderbufferStorage(s.RENDERBUFFER,Fe,b.width,b.height)}}s.bindRenderbuffer(s.RENDERBUFFER,null)}function Re(L,b){if(b&&b.isWebGLCubeRenderTarget)throw new Error("Depth Texture with cube render targets is not supported");if(t.bindFramebuffer(s.FRAMEBUFFER,L),!(b.depthTexture&&b.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");const pe=r.get(b.depthTexture);pe.__renderTarget=b,(!pe.__webglTexture||b.depthTexture.image.width!==b.width||b.depthTexture.image.height!==b.height)&&(b.depthTexture.image.width=b.width,b.depthTexture.image.height=b.height,b.depthTexture.needsUpdate=!0),ce(b.depthTexture,0);const ge=pe.__webglTexture,me=pt(b);if(b.depthTexture.format===Zs)ft(b)?d.framebufferTexture2DMultisampleEXT(s.FRAMEBUFFER,s.DEPTH_ATTACHMENT,s.TEXTURE_2D,ge,0,me):s.framebufferTexture2D(s.FRAMEBUFFER,s.DEPTH_ATTACHMENT,s.TEXTURE_2D,ge,0);else if(b.depthTexture.format===ro)ft(b)?d.framebufferTexture2DMultisampleEXT(s.FRAMEBUFFER,s.DEPTH_STENCIL_ATTACHMENT,s.TEXTURE_2D,ge,0,me):s.framebufferTexture2D(s.FRAMEBUFFER,s.DEPTH_STENCIL_ATTACHMENT,s.TEXTURE_2D,ge,0);else throw new Error("Unknown depthTexture format")}function Oe(L){const b=r.get(L),Z=L.isWebGLCubeRenderTarget===!0;if(b.__boundDepthTexture!==L.depthTexture){const pe=L.depthTexture;if(b.__depthDisposeCallback&&b.__depthDisposeCallback(),pe){const ge=()=>{delete b.__boundDepthTexture,delete b.__depthDisposeCallback,pe.removeEventListener("dispose",ge)};pe.addEventListener("dispose",ge),b.__depthDisposeCallback=ge}b.__boundDepthTexture=pe}if(L.depthTexture&&!b.__autoAllocateDepthBuffer){if(Z)throw new Error("target.depthTexture not supported in Cube render targets");Re(b.__webglFramebuffer,L)}else if(Z){b.__webglDepthbuffer=[];for(let pe=0;pe<6;pe++)if(t.bindFramebuffer(s.FRAMEBUFFER,b.__webglFramebuffer[pe]),b.__webglDepthbuffer[pe]===void 0)b.__webglDepthbuffer[pe]=s.createRenderbuffer(),xe(b.__webglDepthbuffer[pe],L,!1);else{const ge=L.stencilBuffer?s.DEPTH_STENCIL_ATTACHMENT:s.DEPTH_ATTACHMENT,me=b.__webglDepthbuffer[pe];s.bindRenderbuffer(s.RENDERBUFFER,me),s.framebufferRenderbuffer(s.FRAMEBUFFER,ge,s.RENDERBUFFER,me)}}else if(t.bindFramebuffer(s.FRAMEBUFFER,b.__webglFramebuffer),b.__webglDepthbuffer===void 0)b.__webglDepthbuffer=s.createRenderbuffer(),xe(b.__webglDepthbuffer,L,!1);else{const pe=L.stencilBuffer?s.DEPTH_STENCIL_ATTACHMENT:s.DEPTH_ATTACHMENT,ge=b.__webglDepthbuffer;s.bindRenderbuffer(s.RENDERBUFFER,ge),s.framebufferRenderbuffer(s.FRAMEBUFFER,pe,s.RENDERBUFFER,ge)}t.bindFramebuffer(s.FRAMEBUFFER,null)}function et(L,b,Z){const pe=r.get(L);b!==void 0&&Me(pe.__webglFramebuffer,L,L.texture,s.COLOR_ATTACHMENT0,s.TEXTURE_2D,0),Z!==void 0&&Oe(L)}function Nt(L){const b=L.texture,Z=r.get(L),pe=r.get(b);L.addEventListener("dispose",k);const ge=L.textures,me=L.isWebGLCubeRenderTarget===!0,Ve=ge.length>1;if(Ve||(pe.__webglTexture===void 0&&(pe.__webglTexture=s.createTexture()),pe.__version=b.version,u.memory.textures++),me){Z.__webglFramebuffer=[];for(let Ae=0;Ae<6;Ae++)if(b.mipmaps&&b.mipmaps.length>0){Z.__webglFramebuffer[Ae]=[];for(let Fe=0;Fe<b.mipmaps.length;Fe++)Z.__webglFramebuffer[Ae][Fe]=s.createFramebuffer()}else Z.__webglFramebuffer[Ae]=s.createFramebuffer()}else{if(b.mipmaps&&b.mipmaps.length>0){Z.__webglFramebuffer=[];for(let Ae=0;Ae<b.mipmaps.length;Ae++)Z.__webglFramebuffer[Ae]=s.createFramebuffer()}else Z.__webglFramebuffer=s.createFramebuffer();if(Ve)for(let Ae=0,Fe=ge.length;Ae<Fe;Ae++){const lt=r.get(ge[Ae]);lt.__webglTexture===void 0&&(lt.__webglTexture=s.createTexture(),u.memory.textures++)}if(L.samples>0&&ft(L)===!1){Z.__webglMultisampledFramebuffer=s.createFramebuffer(),Z.__webglColorRenderbuffer=[],t.bindFramebuffer(s.FRAMEBUFFER,Z.__webglMultisampledFramebuffer);for(let Ae=0;Ae<ge.length;Ae++){const Fe=ge[Ae];Z.__webglColorRenderbuffer[Ae]=s.createRenderbuffer(),s.bindRenderbuffer(s.RENDERBUFFER,Z.__webglColorRenderbuffer[Ae]);const lt=l.convert(Fe.format,Fe.colorSpace),ye=l.convert(Fe.type),Ce=D(Fe.internalFormat,lt,ye,Fe.colorSpace,L.isXRRenderTarget===!0),Xe=pt(L);s.renderbufferStorageMultisample(s.RENDERBUFFER,Xe,Ce,L.width,L.height),s.framebufferRenderbuffer(s.FRAMEBUFFER,s.COLOR_ATTACHMENT0+Ae,s.RENDERBUFFER,Z.__webglColorRenderbuffer[Ae])}s.bindRenderbuffer(s.RENDERBUFFER,null),L.depthBuffer&&(Z.__webglDepthRenderbuffer=s.createRenderbuffer(),xe(Z.__webglDepthRenderbuffer,L,!0)),t.bindFramebuffer(s.FRAMEBUFFER,null)}}if(me){t.bindTexture(s.TEXTURE_CUBE_MAP,pe.__webglTexture),oe(s.TEXTURE_CUBE_MAP,b);for(let Ae=0;Ae<6;Ae++)if(b.mipmaps&&b.mipmaps.length>0)for(let Fe=0;Fe<b.mipmaps.length;Fe++)Me(Z.__webglFramebuffer[Ae][Fe],L,b,s.COLOR_ATTACHMENT0,s.TEXTURE_CUBE_MAP_POSITIVE_X+Ae,Fe);else Me(Z.__webglFramebuffer[Ae],L,b,s.COLOR_ATTACHMENT0,s.TEXTURE_CUBE_MAP_POSITIVE_X+Ae,0);y(b)&&v(s.TEXTURE_CUBE_MAP),t.unbindTexture()}else if(Ve){for(let Ae=0,Fe=ge.length;Ae<Fe;Ae++){const lt=ge[Ae],ye=r.get(lt);t.bindTexture(s.TEXTURE_2D,ye.__webglTexture),oe(s.TEXTURE_2D,lt),Me(Z.__webglFramebuffer,L,lt,s.COLOR_ATTACHMENT0+Ae,s.TEXTURE_2D,0),y(lt)&&v(s.TEXTURE_2D)}t.unbindTexture()}else{let Ae=s.TEXTURE_2D;if((L.isWebGL3DRenderTarget||L.isWebGLArrayRenderTarget)&&(Ae=L.isWebGL3DRenderTarget?s.TEXTURE_3D:s.TEXTURE_2D_ARRAY),t.bindTexture(Ae,pe.__webglTexture),oe(Ae,b),b.mipmaps&&b.mipmaps.length>0)for(let Fe=0;Fe<b.mipmaps.length;Fe++)Me(Z.__webglFramebuffer[Fe],L,b,s.COLOR_ATTACHMENT0,Ae,Fe);else Me(Z.__webglFramebuffer,L,b,s.COLOR_ATTACHMENT0,Ae,0);y(b)&&v(Ae),t.unbindTexture()}L.depthBuffer&&Oe(L)}function gt(L){const b=L.textures;for(let Z=0,pe=b.length;Z<pe;Z++){const ge=b[Z];if(y(ge)){const me=P(L),Ve=r.get(ge).__webglTexture;t.bindTexture(me,Ve),v(me),t.unbindTexture()}}}const Lt=[],X=[];function sn(L){if(L.samples>0){if(ft(L)===!1){const b=L.textures,Z=L.width,pe=L.height;let ge=s.COLOR_BUFFER_BIT;const me=L.stencilBuffer?s.DEPTH_STENCIL_ATTACHMENT:s.DEPTH_ATTACHMENT,Ve=r.get(L),Ae=b.length>1;if(Ae)for(let Fe=0;Fe<b.length;Fe++)t.bindFramebuffer(s.FRAMEBUFFER,Ve.__webglMultisampledFramebuffer),s.framebufferRenderbuffer(s.FRAMEBUFFER,s.COLOR_ATTACHMENT0+Fe,s.RENDERBUFFER,null),t.bindFramebuffer(s.FRAMEBUFFER,Ve.__webglFramebuffer),s.framebufferTexture2D(s.DRAW_FRAMEBUFFER,s.COLOR_ATTACHMENT0+Fe,s.TEXTURE_2D,null,0);t.bindFramebuffer(s.READ_FRAMEBUFFER,Ve.__webglMultisampledFramebuffer),t.bindFramebuffer(s.DRAW_FRAMEBUFFER,Ve.__webglFramebuffer);for(let Fe=0;Fe<b.length;Fe++){if(L.resolveDepthBuffer&&(L.depthBuffer&&(ge|=s.DEPTH_BUFFER_BIT),L.stencilBuffer&&L.resolveStencilBuffer&&(ge|=s.STENCIL_BUFFER_BIT)),Ae){s.framebufferRenderbuffer(s.READ_FRAMEBUFFER,s.COLOR_ATTACHMENT0,s.RENDERBUFFER,Ve.__webglColorRenderbuffer[Fe]);const lt=r.get(b[Fe]).__webglTexture;s.framebufferTexture2D(s.DRAW_FRAMEBUFFER,s.COLOR_ATTACHMENT0,s.TEXTURE_2D,lt,0)}s.blitFramebuffer(0,0,Z,pe,0,0,Z,pe,ge,s.NEAREST),h===!0&&(Lt.length=0,X.length=0,Lt.push(s.COLOR_ATTACHMENT0+Fe),L.depthBuffer&&L.resolveDepthBuffer===!1&&(Lt.push(me),X.push(me),s.invalidateFramebuffer(s.DRAW_FRAMEBUFFER,X)),s.invalidateFramebuffer(s.READ_FRAMEBUFFER,Lt))}if(t.bindFramebuffer(s.READ_FRAMEBUFFER,null),t.bindFramebuffer(s.DRAW_FRAMEBUFFER,null),Ae)for(let Fe=0;Fe<b.length;Fe++){t.bindFramebuffer(s.FRAMEBUFFER,Ve.__webglMultisampledFramebuffer),s.framebufferRenderbuffer(s.FRAMEBUFFER,s.COLOR_ATTACHMENT0+Fe,s.RENDERBUFFER,Ve.__webglColorRenderbuffer[Fe]);const lt=r.get(b[Fe]).__webglTexture;t.bindFramebuffer(s.FRAMEBUFFER,Ve.__webglFramebuffer),s.framebufferTexture2D(s.DRAW_FRAMEBUFFER,s.COLOR_ATTACHMENT0+Fe,s.TEXTURE_2D,lt,0)}t.bindFramebuffer(s.DRAW_FRAMEBUFFER,Ve.__webglMultisampledFramebuffer)}else if(L.depthBuffer&&L.resolveDepthBuffer===!1&&h){const b=L.stencilBuffer?s.DEPTH_STENCIL_ATTACHMENT:s.DEPTH_ATTACHMENT;s.invalidateFramebuffer(s.DRAW_FRAMEBUFFER,[b])}}}function pt(L){return Math.min(a.maxSamples,L.samples)}function ft(L){const b=r.get(L);return L.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&b.__useRenderToTexture!==!1}function Ze(L){const b=u.render.frame;g.get(L)!==b&&(g.set(L,b),L.update())}function bt(L,b){const Z=L.colorSpace,pe=L.format,ge=L.type;return L.isCompressedTexture===!0||L.isVideoTexture===!0||Z!==so&&Z!==br&&(Pt.getTransfer(Z)===It?(pe!==pi||ge!==Ki)&&console.warn("THREE.WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):console.error("THREE.WebGLTextures: Unsupported texture color space:",Z)),b}function be(L){return typeof HTMLImageElement<"u"&&L instanceof HTMLImageElement?(p.width=L.naturalWidth||L.width,p.height=L.naturalHeight||L.height):typeof VideoFrame<"u"&&L instanceof VideoFrame?(p.width=L.displayWidth,p.height=L.displayHeight):(p.width=L.width,p.height=L.height),p}this.allocateTextureUnit=Y,this.resetTextureUnits=B,this.setTexture2D=ce,this.setTexture2DArray=W,this.setTexture3D=J,this.setTextureCube=O,this.rebindTextures=et,this.setupRenderTarget=Nt,this.updateRenderTargetMipmap=gt,this.updateMultisampleRenderTarget=sn,this.setupDepthRenderbuffer=Oe,this.setupFrameBufferTexture=Me,this.useMultisampledRTT=ft}function bw(s,e){function t(r,a=br){let l;const u=Pt.getTransfer(a);if(r===Ki)return s.UNSIGNED_BYTE;if(r===gf)return s.UNSIGNED_SHORT_4_4_4_4;if(r===vf)return s.UNSIGNED_SHORT_5_5_5_1;if(r===U0)return s.UNSIGNED_INT_5_9_9_9_REV;if(r===D0)return s.BYTE;if(r===I0)return s.SHORT;if(r===ea)return s.UNSIGNED_SHORT;if(r===mf)return s.INT;if(r===os)return s.UNSIGNED_INT;if(r===Wi)return s.FLOAT;if(r===na)return s.HALF_FLOAT;if(r===F0)return s.ALPHA;if(r===k0)return s.RGB;if(r===pi)return s.RGBA;if(r===O0)return s.LUMINANCE;if(r===z0)return s.LUMINANCE_ALPHA;if(r===Zs)return s.DEPTH_COMPONENT;if(r===ro)return s.DEPTH_STENCIL;if(r===B0)return s.RED;if(r===xf)return s.RED_INTEGER;if(r===H0)return s.RG;if(r===_f)return s.RG_INTEGER;if(r===yf)return s.RGBA_INTEGER;if(r===Vl||r===Gl||r===jl||r===Wl)if(u===It)if(l=e.get("WEBGL_compressed_texture_s3tc_srgb"),l!==null){if(r===Vl)return l.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(r===Gl)return l.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(r===jl)return l.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(r===Wl)return l.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(l=e.get("WEBGL_compressed_texture_s3tc"),l!==null){if(r===Vl)return l.COMPRESSED_RGB_S3TC_DXT1_EXT;if(r===Gl)return l.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(r===jl)return l.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(r===Wl)return l.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(r===kd||r===Od||r===zd||r===Bd)if(l=e.get("WEBGL_compressed_texture_pvrtc"),l!==null){if(r===kd)return l.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(r===Od)return l.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(r===zd)return l.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(r===Bd)return l.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(r===Hd||r===Vd||r===Gd)if(l=e.get("WEBGL_compressed_texture_etc"),l!==null){if(r===Hd||r===Vd)return u===It?l.COMPRESSED_SRGB8_ETC2:l.COMPRESSED_RGB8_ETC2;if(r===Gd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:l.COMPRESSED_RGBA8_ETC2_EAC}else return null;if(r===jd||r===Wd||r===Xd||r===Yd||r===$d||r===qd||r===Kd||r===Zd||r===Jd||r===Qd||r===ef||r===tf||r===nf||r===rf)if(l=e.get("WEBGL_compressed_texture_astc"),l!==null){if(r===jd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:l.COMPRESSED_RGBA_ASTC_4x4_KHR;if(r===Wd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:l.COMPRESSED_RGBA_ASTC_5x4_KHR;if(r===Xd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:l.COMPRESSED_RGBA_ASTC_5x5_KHR;if(r===Yd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:l.COMPRESSED_RGBA_ASTC_6x5_KHR;if(r===$d)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:l.COMPRESSED_RGBA_ASTC_6x6_KHR;if(r===qd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:l.COMPRESSED_RGBA_ASTC_8x5_KHR;if(r===Kd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:l.COMPRESSED_RGBA_ASTC_8x6_KHR;if(r===Zd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:l.COMPRESSED_RGBA_ASTC_8x8_KHR;if(r===Jd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:l.COMPRESSED_RGBA_ASTC_10x5_KHR;if(r===Qd)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:l.COMPRESSED_RGBA_ASTC_10x6_KHR;if(r===ef)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:l.COMPRESSED_RGBA_ASTC_10x8_KHR;if(r===tf)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:l.COMPRESSED_RGBA_ASTC_10x10_KHR;if(r===nf)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:l.COMPRESSED_RGBA_ASTC_12x10_KHR;if(r===rf)return u===It?l.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:l.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(r===Xl||r===sf||r===of)if(l=e.get("EXT_texture_compression_bptc"),l!==null){if(r===Xl)return u===It?l.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:l.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(r===sf)return l.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(r===of)return l.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(r===V0||r===af||r===lf||r===cf)if(l=e.get("EXT_texture_compression_rgtc"),l!==null){if(r===Xl)return l.COMPRESSED_RED_RGTC1_EXT;if(r===af)return l.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(r===lf)return l.COMPRESSED_RED_GREEN_RGTC2_EXT;if(r===cf)return l.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return r===io?s.UNSIGNED_INT_24_8:s[r]!==void 0?s[r]:null}return{convert:t}}const Aw={type:"move"};class Md{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new Yi,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new Yi,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new K,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new K),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new Yi,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new K,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new K),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const t=this._hand;if(t)for(const r of e.hand.values())this._getHandJoint(t,r)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,t,r){let a=null,l=null,u=null;const d=this._targetRay,h=this._grip,p=this._hand;if(e&&t.session.visibilityState!=="visible-blurred"){if(p&&e.hand){u=!0;for(const w of e.hand.values()){const y=t.getJointPose(w,r),v=this._getHandJoint(p,w);y!==null&&(v.matrix.fromArray(y.transform.matrix),v.matrix.decompose(v.position,v.rotation,v.scale),v.matrixWorldNeedsUpdate=!0,v.jointRadius=y.radius),v.visible=y!==null}const g=p.joints["index-finger-tip"],x=p.joints["thumb-tip"],_=g.position.distanceTo(x.position),S=.02,E=.005;p.inputState.pinching&&_>S+E?(p.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!p.inputState.pinching&&_<=S-E&&(p.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else h!==null&&e.gripSpace&&(l=t.getPose(e.gripSpace,r),l!==null&&(h.matrix.fromArray(l.transform.matrix),h.matrix.decompose(h.position,h.rotation,h.scale),h.matrixWorldNeedsUpdate=!0,l.linearVelocity?(h.hasLinearVelocity=!0,h.linearVelocity.copy(l.linearVelocity)):h.hasLinearVelocity=!1,l.angularVelocity?(h.hasAngularVelocity=!0,h.angularVelocity.copy(l.angularVelocity)):h.hasAngularVelocity=!1));d!==null&&(a=t.getPose(e.targetRaySpace,r),a===null&&l!==null&&(a=l),a!==null&&(d.matrix.fromArray(a.transform.matrix),d.matrix.decompose(d.position,d.rotation,d.scale),d.matrixWorldNeedsUpdate=!0,a.linearVelocity?(d.hasLinearVelocity=!0,d.linearVelocity.copy(a.linearVelocity)):d.hasLinearVelocity=!1,a.angularVelocity?(d.hasAngularVelocity=!0,d.angularVelocity.copy(a.angularVelocity)):d.hasAngularVelocity=!1,this.dispatchEvent(Aw)))}return d!==null&&(d.visible=a!==null),h!==null&&(h.visible=l!==null),p!==null&&(p.visible=u!==null),this}_getHandJoint(e,t){if(e.joints[t.jointName]===void 0){const r=new Yi;r.matrixAutoUpdate=!1,r.visible=!1,e.joints[t.jointName]=r,e.add(r)}return e.joints[t.jointName]}}const Cw=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,Rw=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class Pw{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,t,r){if(this.texture===null){const a=new zn,l=e.properties.get(a);l.__webglTexture=t.texture,(t.depthNear!=r.depthNear||t.depthFar!=r.depthFar)&&(this.depthNear=t.depthNear,this.depthFar=t.depthFar),this.texture=a}}getMesh(e){if(this.texture!==null&&this.mesh===null){const t=e.cameras[0].viewport,r=new Pr({vertexShader:Cw,fragmentShader:Rw,uniforms:{depthColor:{value:this.texture},depthWidth:{value:t.z},depthHeight:{value:t.w}}});this.mesh=new Tt(new Nr(20,20),r)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class Nw extends ao{constructor(e,t){super();const r=this;let a=null,l=1,u=null,d="local-floor",h=1,p=null,g=null,x=null,_=null,S=null,E=null;const w=new Pw,y=t.getContextAttributes();let v=null,P=null;const D=[],R=[],F=new Ke;let I=null;const k=new ti;k.viewport=new $t;const j=new ti;j.viewport=new $t;const N=[k,j],A=new qy;let V=null,B=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(ne){let fe=D[ne];return fe===void 0&&(fe=new Md,D[ne]=fe),fe.getTargetRaySpace()},this.getControllerGrip=function(ne){let fe=D[ne];return fe===void 0&&(fe=new Md,D[ne]=fe),fe.getGripSpace()},this.getHand=function(ne){let fe=D[ne];return fe===void 0&&(fe=new Md,D[ne]=fe),fe.getHandSpace()};function Y(ne){const fe=R.indexOf(ne.inputSource);if(fe===-1)return;const Me=D[fe];Me!==void 0&&(Me.update(ne.inputSource,ne.frame,p||u),Me.dispatchEvent({type:ne.type,data:ne.inputSource}))}function ee(){a.removeEventListener("select",Y),a.removeEventListener("selectstart",Y),a.removeEventListener("selectend",Y),a.removeEventListener("squeeze",Y),a.removeEventListener("squeezestart",Y),a.removeEventListener("squeezeend",Y),a.removeEventListener("end",ee),a.removeEventListener("inputsourceschange",ce);for(let ne=0;ne<D.length;ne++){const fe=R[ne];fe!==null&&(R[ne]=null,D[ne].disconnect(fe))}V=null,B=null,w.reset(),e.setRenderTarget(v),S=null,_=null,x=null,a=null,P=null,Ne.stop(),r.isPresenting=!1,e.setPixelRatio(I),e.setSize(F.width,F.height,!1),r.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(ne){l=ne,r.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(ne){d=ne,r.isPresenting===!0&&console.warn("THREE.WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return p||u},this.setReferenceSpace=function(ne){p=ne},this.getBaseLayer=function(){return _!==null?_:S},this.getBinding=function(){return x},this.getFrame=function(){return E},this.getSession=function(){return a},this.setSession=async function(ne){if(a=ne,a!==null){if(v=e.getRenderTarget(),a.addEventListener("select",Y),a.addEventListener("selectstart",Y),a.addEventListener("selectend",Y),a.addEventListener("squeeze",Y),a.addEventListener("squeezestart",Y),a.addEventListener("squeezeend",Y),a.addEventListener("end",ee),a.addEventListener("inputsourceschange",ce),y.xrCompatible!==!0&&await t.makeXRCompatible(),I=e.getPixelRatio(),e.getSize(F),a.renderState.layers===void 0){const fe={antialias:y.antialias,alpha:!0,depth:y.depth,stencil:y.stencil,framebufferScaleFactor:l};S=new XRWebGLLayer(a,t,fe),a.updateRenderState({baseLayer:S}),e.setPixelRatio(1),e.setSize(S.framebufferWidth,S.framebufferHeight,!1),P=new as(S.framebufferWidth,S.framebufferHeight,{format:pi,type:Ki,colorSpace:e.outputColorSpace,stencilBuffer:y.stencil})}else{let fe=null,Me=null,xe=null;y.depth&&(xe=y.stencil?t.DEPTH24_STENCIL8:t.DEPTH_COMPONENT24,fe=y.stencil?ro:Zs,Me=y.stencil?io:os);const Re={colorFormat:t.RGBA8,depthFormat:xe,scaleFactor:l};x=new XRWebGLBinding(a,t),_=x.createProjectionLayer(Re),a.updateRenderState({layers:[_]}),e.setPixelRatio(1),e.setSize(_.textureWidth,_.textureHeight,!1),P=new as(_.textureWidth,_.textureHeight,{format:pi,type:Ki,depthTexture:new ng(_.textureWidth,_.textureHeight,Me,void 0,void 0,void 0,void 0,void 0,void 0,fe),stencilBuffer:y.stencil,colorSpace:e.outputColorSpace,samples:y.antialias?4:0,resolveDepthBuffer:_.ignoreDepthValues===!1})}P.isXRRenderTarget=!0,this.setFoveation(h),p=null,u=await a.requestReferenceSpace(d),Ne.setContext(a),Ne.start(),r.isPresenting=!0,r.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(a!==null)return a.environmentBlendMode},this.getDepthTexture=function(){return w.getDepthTexture()};function ce(ne){for(let fe=0;fe<ne.removed.length;fe++){const Me=ne.removed[fe],xe=R.indexOf(Me);xe>=0&&(R[xe]=null,D[xe].disconnect(Me))}for(let fe=0;fe<ne.added.length;fe++){const Me=ne.added[fe];let xe=R.indexOf(Me);if(xe===-1){for(let Oe=0;Oe<D.length;Oe++)if(Oe>=R.length){R.push(Me),xe=Oe;break}else if(R[Oe]===null){R[Oe]=Me,xe=Oe;break}if(xe===-1)break}const Re=D[xe];Re&&Re.connect(Me)}}const W=new K,J=new K;function O(ne,fe,Me){W.setFromMatrixPosition(fe.matrixWorld),J.setFromMatrixPosition(Me.matrixWorld);const xe=W.distanceTo(J),Re=fe.projectionMatrix.elements,Oe=Me.projectionMatrix.elements,et=Re[14]/(Re[10]-1),Nt=Re[14]/(Re[10]+1),gt=(Re[9]+1)/Re[5],Lt=(Re[9]-1)/Re[5],X=(Re[8]-1)/Re[0],sn=(Oe[8]+1)/Oe[0],pt=et*X,ft=et*sn,Ze=xe/(-X+sn),bt=Ze*-X;if(fe.matrixWorld.decompose(ne.position,ne.quaternion,ne.scale),ne.translateX(bt),ne.translateZ(Ze),ne.matrixWorld.compose(ne.position,ne.quaternion,ne.scale),ne.matrixWorldInverse.copy(ne.matrixWorld).invert(),Re[10]===-1)ne.projectionMatrix.copy(fe.projectionMatrix),ne.projectionMatrixInverse.copy(fe.projectionMatrixInverse);else{const be=et+Ze,L=Nt+Ze,b=pt-bt,Z=ft+(xe-bt),pe=gt*Nt/L*be,ge=Lt*Nt/L*be;ne.projectionMatrix.makePerspective(b,Z,pe,ge,be,L),ne.projectionMatrixInverse.copy(ne.projectionMatrix).invert()}}function ae(ne,fe){fe===null?ne.matrixWorld.copy(ne.matrix):ne.matrixWorld.multiplyMatrices(fe.matrixWorld,ne.matrix),ne.matrixWorldInverse.copy(ne.matrixWorld).invert()}this.updateCamera=function(ne){if(a===null)return;let fe=ne.near,Me=ne.far;w.texture!==null&&(w.depthNear>0&&(fe=w.depthNear),w.depthFar>0&&(Me=w.depthFar)),A.near=j.near=k.near=fe,A.far=j.far=k.far=Me,(V!==A.near||B!==A.far)&&(a.updateRenderState({depthNear:A.near,depthFar:A.far}),V=A.near,B=A.far),k.layers.mask=ne.layers.mask|2,j.layers.mask=ne.layers.mask|4,A.layers.mask=k.layers.mask|j.layers.mask;const xe=ne.parent,Re=A.cameras;ae(A,xe);for(let Oe=0;Oe<Re.length;Oe++)ae(Re[Oe],xe);Re.length===2?O(A,k,j):A.projectionMatrix.copy(k.projectionMatrix),se(ne,A,xe)};function se(ne,fe,Me){Me===null?ne.matrix.copy(fe.matrixWorld):(ne.matrix.copy(Me.matrixWorld),ne.matrix.invert(),ne.matrix.multiply(fe.matrixWorld)),ne.matrix.decompose(ne.position,ne.quaternion,ne.scale),ne.updateMatrixWorld(!0),ne.projectionMatrix.copy(fe.projectionMatrix),ne.projectionMatrixInverse.copy(fe.projectionMatrixInverse),ne.isPerspectiveCamera&&(ne.fov=ta*2*Math.atan(1/ne.projectionMatrix.elements[5]),ne.zoom=1)}this.getCamera=function(){return A},this.getFoveation=function(){if(!(_===null&&S===null))return h},this.setFoveation=function(ne){h=ne,_!==null&&(_.fixedFoveation=ne),S!==null&&S.fixedFoveation!==void 0&&(S.fixedFoveation=ne)},this.hasDepthSensing=function(){return w.texture!==null},this.getDepthSensingMesh=function(){return w.getMesh(A)};let z=null;function oe(ne,fe){if(g=fe.getViewerPose(p||u),E=fe,g!==null){const Me=g.views;S!==null&&(e.setRenderTargetFramebuffer(P,S.framebuffer),e.setRenderTarget(P));let xe=!1;Me.length!==A.cameras.length&&(A.cameras.length=0,xe=!0);for(let Oe=0;Oe<Me.length;Oe++){const et=Me[Oe];let Nt=null;if(S!==null)Nt=S.getViewport(et);else{const Lt=x.getViewSubImage(_,et);Nt=Lt.viewport,Oe===0&&(e.setRenderTargetTextures(P,Lt.colorTexture,_.ignoreDepthValues?void 0:Lt.depthStencilTexture),e.setRenderTarget(P))}let gt=N[Oe];gt===void 0&&(gt=new ti,gt.layers.enable(Oe),gt.viewport=new $t,N[Oe]=gt),gt.matrix.fromArray(et.transform.matrix),gt.matrix.decompose(gt.position,gt.quaternion,gt.scale),gt.projectionMatrix.fromArray(et.projectionMatrix),gt.projectionMatrixInverse.copy(gt.projectionMatrix).invert(),gt.viewport.set(Nt.x,Nt.y,Nt.width,Nt.height),Oe===0&&(A.matrix.copy(gt.matrix),A.matrix.decompose(A.position,A.quaternion,A.scale)),xe===!0&&A.cameras.push(gt)}const Re=a.enabledFeatures;if(Re&&Re.includes("depth-sensing")){const Oe=x.getDepthInformation(Me[0]);Oe&&Oe.isValid&&Oe.texture&&w.init(e,Oe,a.renderState)}}for(let Me=0;Me<D.length;Me++){const xe=R[Me],Re=D[Me];xe!==null&&Re!==void 0&&Re.update(xe,fe,p||u)}z&&z(ne,fe),fe.detectedPlanes&&r.dispatchEvent({type:"planesdetected",data:fe}),E=null}const Ne=new cg;Ne.setAnimationLoop(oe),this.setAnimationLoop=function(ne){z=ne},this.dispose=function(){}}}const Qr=new Ti,Lw=new Vt;function Dw(s,e){function t(y,v){y.matrixAutoUpdate===!0&&y.updateMatrix(),v.value.copy(y.matrix)}function r(y,v){v.color.getRGB(y.fogColor.value,Q0(s)),v.isFog?(y.fogNear.value=v.near,y.fogFar.value=v.far):v.isFogExp2&&(y.fogDensity.value=v.density)}function a(y,v,P,D,R){v.isMeshBasicMaterial||v.isMeshLambertMaterial?l(y,v):v.isMeshToonMaterial?(l(y,v),x(y,v)):v.isMeshPhongMaterial?(l(y,v),g(y,v)):v.isMeshStandardMaterial?(l(y,v),_(y,v),v.isMeshPhysicalMaterial&&S(y,v,R)):v.isMeshMatcapMaterial?(l(y,v),E(y,v)):v.isMeshDepthMaterial?l(y,v):v.isMeshDistanceMaterial?(l(y,v),w(y,v)):v.isMeshNormalMaterial?l(y,v):v.isLineBasicMaterial?(u(y,v),v.isLineDashedMaterial&&d(y,v)):v.isPointsMaterial?h(y,v,P,D):v.isSpriteMaterial?p(y,v):v.isShadowMaterial?(y.color.value.copy(v.color),y.opacity.value=v.opacity):v.isShaderMaterial&&(v.uniformsNeedUpdate=!1)}function l(y,v){y.opacity.value=v.opacity,v.color&&y.diffuse.value.copy(v.color),v.emissive&&y.emissive.value.copy(v.emissive).multiplyScalar(v.emissiveIntensity),v.map&&(y.map.value=v.map,t(v.map,y.mapTransform)),v.alphaMap&&(y.alphaMap.value=v.alphaMap,t(v.alphaMap,y.alphaMapTransform)),v.bumpMap&&(y.bumpMap.value=v.bumpMap,t(v.bumpMap,y.bumpMapTransform),y.bumpScale.value=v.bumpScale,v.side===On&&(y.bumpScale.value*=-1)),v.normalMap&&(y.normalMap.value=v.normalMap,t(v.normalMap,y.normalMapTransform),y.normalScale.value.copy(v.normalScale),v.side===On&&y.normalScale.value.negate()),v.displacementMap&&(y.displacementMap.value=v.displacementMap,t(v.displacementMap,y.displacementMapTransform),y.displacementScale.value=v.displacementScale,y.displacementBias.value=v.displacementBias),v.emissiveMap&&(y.emissiveMap.value=v.emissiveMap,t(v.emissiveMap,y.emissiveMapTransform)),v.specularMap&&(y.specularMap.value=v.specularMap,t(v.specularMap,y.specularMapTransform)),v.alphaTest>0&&(y.alphaTest.value=v.alphaTest);const P=e.get(v),D=P.envMap,R=P.envMapRotation;D&&(y.envMap.value=D,Qr.copy(R),Qr.x*=-1,Qr.y*=-1,Qr.z*=-1,D.isCubeTexture&&D.isRenderTargetTexture===!1&&(Qr.y*=-1,Qr.z*=-1),y.envMapRotation.value.setFromMatrix4(Lw.makeRotationFromEuler(Qr)),y.flipEnvMap.value=D.isCubeTexture&&D.isRenderTargetTexture===!1?-1:1,y.reflectivity.value=v.reflectivity,y.ior.value=v.ior,y.refractionRatio.value=v.refractionRatio),v.lightMap&&(y.lightMap.value=v.lightMap,y.lightMapIntensity.value=v.lightMapIntensity,t(v.lightMap,y.lightMapTransform)),v.aoMap&&(y.aoMap.value=v.aoMap,y.aoMapIntensity.value=v.aoMapIntensity,t(v.aoMap,y.aoMapTransform))}function u(y,v){y.diffuse.value.copy(v.color),y.opacity.value=v.opacity,v.map&&(y.map.value=v.map,t(v.map,y.mapTransform))}function d(y,v){y.dashSize.value=v.dashSize,y.totalSize.value=v.dashSize+v.gapSize,y.scale.value=v.scale}function h(y,v,P,D){y.diffuse.value.copy(v.color),y.opacity.value=v.opacity,y.size.value=v.size*P,y.scale.value=D*.5,v.map&&(y.map.value=v.map,t(v.map,y.uvTransform)),v.alphaMap&&(y.alphaMap.value=v.alphaMap,t(v.alphaMap,y.alphaMapTransform)),v.alphaTest>0&&(y.alphaTest.value=v.alphaTest)}function p(y,v){y.diffuse.value.copy(v.color),y.opacity.value=v.opacity,y.rotation.value=v.rotation,v.map&&(y.map.value=v.map,t(v.map,y.mapTransform)),v.alphaMap&&(y.alphaMap.value=v.alphaMap,t(v.alphaMap,y.alphaMapTransform)),v.alphaTest>0&&(y.alphaTest.value=v.alphaTest)}function g(y,v){y.specular.value.copy(v.specular),y.shininess.value=Math.max(v.shininess,1e-4)}function x(y,v){v.gradientMap&&(y.gradientMap.value=v.gradientMap)}function _(y,v){y.metalness.value=v.metalness,v.metalnessMap&&(y.metalnessMap.value=v.metalnessMap,t(v.metalnessMap,y.metalnessMapTransform)),y.roughness.value=v.roughness,v.roughnessMap&&(y.roughnessMap.value=v.roughnessMap,t(v.roughnessMap,y.roughnessMapTransform)),v.envMap&&(y.envMapIntensity.value=v.envMapIntensity)}function S(y,v,P){y.ior.value=v.ior,v.sheen>0&&(y.sheenColor.value.copy(v.sheenColor).multiplyScalar(v.sheen),y.sheenRoughness.value=v.sheenRoughness,v.sheenColorMap&&(y.sheenColorMap.value=v.sheenColorMap,t(v.sheenColorMap,y.sheenColorMapTransform)),v.sheenRoughnessMap&&(y.sheenRoughnessMap.value=v.sheenRoughnessMap,t(v.sheenRoughnessMap,y.sheenRoughnessMapTransform))),v.clearcoat>0&&(y.clearcoat.value=v.clearcoat,y.clearcoatRoughness.value=v.clearcoatRoughness,v.clearcoatMap&&(y.clearcoatMap.value=v.clearcoatMap,t(v.clearcoatMap,y.clearcoatMapTransform)),v.clearcoatRoughnessMap&&(y.clearcoatRoughnessMap.value=v.clearcoatRoughnessMap,t(v.clearcoatRoughnessMap,y.clearcoatRoughnessMapTransform)),v.clearcoatNormalMap&&(y.clearcoatNormalMap.value=v.clearcoatNormalMap,t(v.clearcoatNormalMap,y.clearcoatNormalMapTransform),y.clearcoatNormalScale.value.copy(v.clearcoatNormalScale),v.side===On&&y.clearcoatNormalScale.value.negate())),v.dispersion>0&&(y.dispersion.value=v.dispersion),v.iridescence>0&&(y.iridescence.value=v.iridescence,y.iridescenceIOR.value=v.iridescenceIOR,y.iridescenceThicknessMinimum.value=v.iridescenceThicknessRange[0],y.iridescenceThicknessMaximum.value=v.iridescenceThicknessRange[1],v.iridescenceMap&&(y.iridescenceMap.value=v.iridescenceMap,t(v.iridescenceMap,y.iridescenceMapTransform)),v.iridescenceThicknessMap&&(y.iridescenceThicknessMap.value=v.iridescenceThicknessMap,t(v.iridescenceThicknessMap,y.iridescenceThicknessMapTransform))),v.transmission>0&&(y.transmission.value=v.transmission,y.transmissionSamplerMap.value=P.texture,y.transmissionSamplerSize.value.set(P.width,P.height),v.transmissionMap&&(y.transmissionMap.value=v.transmissionMap,t(v.transmissionMap,y.transmissionMapTransform)),y.thickness.value=v.thickness,v.thicknessMap&&(y.thicknessMap.value=v.thicknessMap,t(v.thicknessMap,y.thicknessMapTransform)),y.attenuationDistance.value=v.attenuationDistance,y.attenuationColor.value.copy(v.attenuationColor)),v.anisotropy>0&&(y.anisotropyVector.value.set(v.anisotropy*Math.cos(v.anisotropyRotation),v.anisotropy*Math.sin(v.anisotropyRotation)),v.anisotropyMap&&(y.anisotropyMap.value=v.anisotropyMap,t(v.anisotropyMap,y.anisotropyMapTransform))),y.specularIntensity.value=v.specularIntensity,y.specularColor.value.copy(v.specularColor),v.specularColorMap&&(y.specularColorMap.value=v.specularColorMap,t(v.specularColorMap,y.specularColorMapTransform)),v.specularIntensityMap&&(y.specularIntensityMap.value=v.specularIntensityMap,t(v.specularIntensityMap,y.specularIntensityMapTransform))}function E(y,v){v.matcap&&(y.matcap.value=v.matcap)}function w(y,v){const P=e.get(v).light;y.referencePosition.value.setFromMatrixPosition(P.matrixWorld),y.nearDistance.value=P.shadow.camera.near,y.farDistance.value=P.shadow.camera.far}return{refreshFogUniforms:r,refreshMaterialUniforms:a}}function Iw(s,e,t,r){let a={},l={},u=[];const d=s.getParameter(s.MAX_UNIFORM_BUFFER_BINDINGS);function h(P,D){const R=D.program;r.uniformBlockBinding(P,R)}function p(P,D){let R=a[P.id];R===void 0&&(E(P),R=g(P),a[P.id]=R,P.addEventListener("dispose",y));const F=D.program;r.updateUBOMapping(P,F);const I=e.render.frame;l[P.id]!==I&&(_(P),l[P.id]=I)}function g(P){const D=x();P.__bindingPointIndex=D;const R=s.createBuffer(),F=P.__size,I=P.usage;return s.bindBuffer(s.UNIFORM_BUFFER,R),s.bufferData(s.UNIFORM_BUFFER,F,I),s.bindBuffer(s.UNIFORM_BUFFER,null),s.bindBufferBase(s.UNIFORM_BUFFER,D,R),R}function x(){for(let P=0;P<d;P++)if(u.indexOf(P)===-1)return u.push(P),P;return console.error("THREE.WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function _(P){const D=a[P.id],R=P.uniforms,F=P.__cache;s.bindBuffer(s.UNIFORM_BUFFER,D);for(let I=0,k=R.length;I<k;I++){const j=Array.isArray(R[I])?R[I]:[R[I]];for(let N=0,A=j.length;N<A;N++){const V=j[N];if(S(V,I,N,F)===!0){const B=V.__offset,Y=Array.isArray(V.value)?V.value:[V.value];let ee=0;for(let ce=0;ce<Y.length;ce++){const W=Y[ce],J=w(W);typeof W=="number"||typeof W=="boolean"?(V.__data[0]=W,s.bufferSubData(s.UNIFORM_BUFFER,B+ee,V.__data)):W.isMatrix3?(V.__data[0]=W.elements[0],V.__data[1]=W.elements[1],V.__data[2]=W.elements[2],V.__data[3]=0,V.__data[4]=W.elements[3],V.__data[5]=W.elements[4],V.__data[6]=W.elements[5],V.__data[7]=0,V.__data[8]=W.elements[6],V.__data[9]=W.elements[7],V.__data[10]=W.elements[8],V.__data[11]=0):(W.toArray(V.__data,ee),ee+=J.storage/Float32Array.BYTES_PER_ELEMENT)}s.bufferSubData(s.UNIFORM_BUFFER,B,V.__data)}}}s.bindBuffer(s.UNIFORM_BUFFER,null)}function S(P,D,R,F){const I=P.value,k=D+"_"+R;if(F[k]===void 0)return typeof I=="number"||typeof I=="boolean"?F[k]=I:F[k]=I.clone(),!0;{const j=F[k];if(typeof I=="number"||typeof I=="boolean"){if(j!==I)return F[k]=I,!0}else if(j.equals(I)===!1)return j.copy(I),!0}return!1}function E(P){const D=P.uniforms;let R=0;const F=16;for(let k=0,j=D.length;k<j;k++){const N=Array.isArray(D[k])?D[k]:[D[k]];for(let A=0,V=N.length;A<V;A++){const B=N[A],Y=Array.isArray(B.value)?B.value:[B.value];for(let ee=0,ce=Y.length;ee<ce;ee++){const W=Y[ee],J=w(W),O=R%F,ae=O%J.boundary,se=O+ae;R+=ae,se!==0&&F-se<J.storage&&(R+=F-se),B.__data=new Float32Array(J.storage/Float32Array.BYTES_PER_ELEMENT),B.__offset=R,R+=J.storage}}}const I=R%F;return I>0&&(R+=F-I),P.__size=R,P.__cache={},this}function w(P){const D={boundary:0,storage:0};return typeof P=="number"||typeof P=="boolean"?(D.boundary=4,D.storage=4):P.isVector2?(D.boundary=8,D.storage=8):P.isVector3||P.isColor?(D.boundary=16,D.storage=12):P.isVector4?(D.boundary=16,D.storage=16):P.isMatrix3?(D.boundary=48,D.storage=48):P.isMatrix4?(D.boundary=64,D.storage=64):P.isTexture?console.warn("THREE.WebGLRenderer: Texture samplers can not be part of an uniforms group."):console.warn("THREE.WebGLRenderer: Unsupported uniform value type.",P),D}function y(P){const D=P.target;D.removeEventListener("dispose",y);const R=u.indexOf(D.__bindingPointIndex);u.splice(R,1),s.deleteBuffer(a[D.id]),delete a[D.id],delete l[D.id]}function v(){for(const P in a)s.deleteBuffer(a[P]);u=[],a={},l={}}return{bind:h,update:p,dispose:v}}class Uw{constructor(e={}){const{canvas:t=ty(),context:r=null,depth:a=!0,stencil:l=!1,alpha:u=!1,antialias:d=!1,premultipliedAlpha:h=!0,preserveDrawingBuffer:p=!1,powerPreference:g="default",failIfMajorPerformanceCaveat:x=!1,reverseDepthBuffer:_=!1}=e;this.isWebGLRenderer=!0;let S;if(r!==null){if(typeof WebGLRenderingContext<"u"&&r instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");S=r.getContextAttributes().alpha}else S=u;const E=new Uint32Array(4),w=new Int32Array(4);let y=null,v=null;const P=[],D=[];this.domElement=t,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this._outputColorSpace=ei,this.toneMapping=Cr,this.toneMappingExposure=1;const R=this;let F=!1,I=0,k=0,j=null,N=-1,A=null;const V=new $t,B=new $t;let Y=null;const ee=new yt(0);let ce=0,W=t.width,J=t.height,O=1,ae=null,se=null;const z=new $t(0,0,W,J),oe=new $t(0,0,W,J);let Ne=!1;const ne=new Ef;let fe=!1,Me=!1;const xe=new Vt,Re=new Vt,Oe=new K,et=new $t,Nt={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let gt=!1;function Lt(){return j===null?O:1}let X=r;function sn(C,Q){return t.getContext(C,Q)}try{const C={alpha:!0,depth:a,stencil:l,antialias:d,premultipliedAlpha:h,preserveDrawingBuffer:p,powerPreference:g,failIfMajorPerformanceCaveat:x};if("setAttribute"in t&&t.setAttribute("data-engine",`three.js r${pf}`),t.addEventListener("webglcontextlost",he,!1),t.addEventListener("webglcontextrestored",Pe,!1),t.addEventListener("webglcontextcreationerror",Ie,!1),X===null){const Q="webgl2";if(X=sn(Q,C),X===null)throw sn(Q)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(C){throw console.error("THREE.WebGLRenderer: "+C.message),C}let pt,ft,Ze,bt,be,L,b,Z,pe,ge,me,Ve,Ae,Fe,lt,ye,Ce,Xe,Je,De,ct,Be,ke,H;function Ee(){pt=new jM(X),pt.init(),Be=new bw(X,pt),ft=new OM(X,pt,e,Be),Ze=new ww(X,pt),ft.reverseDepthBuffer&&_&&Ze.buffers.depth.setReversed(!0),bt=new YM(X),be=new dw,L=new Tw(X,pt,Ze,be,ft,Be,bt),b=new BM(R),Z=new GM(R),pe=new e1(X),ke=new FM(X,pe),ge=new WM(X,pe,bt,ke),me=new qM(X,ge,pe,bt),Je=new $M(X,ft,L),ye=new zM(be),Ve=new uw(R,b,Z,pt,ft,ke,ye),Ae=new Dw(R,be),Fe=new hw,lt=new _w(pt),Xe=new UM(R,b,Z,Ze,me,S,h),Ce=new Mw(R,me,ft),H=new Iw(X,bt,ft,Ze),De=new kM(X,pt,bt),ct=new XM(X,pt,bt),bt.programs=Ve.programs,R.capabilities=ft,R.extensions=pt,R.properties=be,R.renderLists=Fe,R.shadowMap=Ce,R.state=Ze,R.info=bt}Ee();const re=new Nw(R,X);this.xr=re,this.getContext=function(){return X},this.getContextAttributes=function(){return X.getContextAttributes()},this.forceContextLoss=function(){const C=pt.get("WEBGL_lose_context");C&&C.loseContext()},this.forceContextRestore=function(){const C=pt.get("WEBGL_lose_context");C&&C.restoreContext()},this.getPixelRatio=function(){return O},this.setPixelRatio=function(C){C!==void 0&&(O=C,this.setSize(W,J,!1))},this.getSize=function(C){return C.set(W,J)},this.setSize=function(C,Q,ue=!0){if(re.isPresenting){console.warn("THREE.WebGLRenderer: Can't change size while VR device is presenting.");return}W=C,J=Q,t.width=Math.floor(C*O),t.height=Math.floor(Q*O),ue===!0&&(t.style.width=C+"px",t.style.height=Q+"px"),this.setViewport(0,0,C,Q)},this.getDrawingBufferSize=function(C){return C.set(W*O,J*O).floor()},this.setDrawingBufferSize=function(C,Q,ue){W=C,J=Q,O=ue,t.width=Math.floor(C*ue),t.height=Math.floor(Q*ue),this.setViewport(0,0,C,Q)},this.getCurrentViewport=function(C){return C.copy(V)},this.getViewport=function(C){return C.copy(z)},this.setViewport=function(C,Q,ue,de){C.isVector4?z.set(C.x,C.y,C.z,C.w):z.set(C,Q,ue,de),Ze.viewport(V.copy(z).multiplyScalar(O).round())},this.getScissor=function(C){return C.copy(oe)},this.setScissor=function(C,Q,ue,de){C.isVector4?oe.set(C.x,C.y,C.z,C.w):oe.set(C,Q,ue,de),Ze.scissor(B.copy(oe).multiplyScalar(O).round())},this.getScissorTest=function(){return Ne},this.setScissorTest=function(C){Ze.setScissorTest(Ne=C)},this.setOpaqueSort=function(C){ae=C},this.setTransparentSort=function(C){se=C},this.getClearColor=function(C){return C.copy(Xe.getClearColor())},this.setClearColor=function(){Xe.setClearColor.apply(Xe,arguments)},this.getClearAlpha=function(){return Xe.getClearAlpha()},this.setClearAlpha=function(){Xe.setClearAlpha.apply(Xe,arguments)},this.clear=function(C=!0,Q=!0,ue=!0){let de=0;if(C){let $=!1;if(j!==null){const we=j.texture.format;$=we===yf||we===_f||we===xf}if($){const we=j.texture.type,Le=we===Ki||we===os||we===ea||we===io||we===gf||we===vf,He=Xe.getClearColor(),Ge=Xe.getClearAlpha(),st=He.r,ot=He.g,Qe=He.b;Le?(E[0]=st,E[1]=ot,E[2]=Qe,E[3]=Ge,X.clearBufferuiv(X.COLOR,0,E)):(w[0]=st,w[1]=ot,w[2]=Qe,w[3]=Ge,X.clearBufferiv(X.COLOR,0,w))}else de|=X.COLOR_BUFFER_BIT}Q&&(de|=X.DEPTH_BUFFER_BIT),ue&&(de|=X.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),X.clear(de)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.dispose=function(){t.removeEventListener("webglcontextlost",he,!1),t.removeEventListener("webglcontextrestored",Pe,!1),t.removeEventListener("webglcontextcreationerror",Ie,!1),Xe.dispose(),Fe.dispose(),lt.dispose(),be.dispose(),b.dispose(),Z.dispose(),me.dispose(),ke.dispose(),H.dispose(),Ve.dispose(),re.dispose(),re.removeEventListener("sessionstart",ls),re.removeEventListener("sessionend",Zi),Ai.stop()};function he(C){C.preventDefault(),console.log("THREE.WebGLRenderer: Context Lost."),F=!0}function Pe(){console.log("THREE.WebGLRenderer: Context Restored."),F=!1;const C=bt.autoReset,Q=Ce.enabled,ue=Ce.autoUpdate,de=Ce.needsUpdate,$=Ce.type;Ee(),bt.autoReset=C,Ce.enabled=Q,Ce.autoUpdate=ue,Ce.needsUpdate=de,Ce.type=$}function Ie(C){console.error("THREE.WebGLRenderer: A WebGL context could not be created. Reason: ",C.statusMessage)}function ut(C){const Q=C.target;Q.removeEventListener("dispose",ut),kt(Q)}function kt(C){Qt(C),be.remove(C)}function Qt(C){const Q=be.get(C).programs;Q!==void 0&&(Q.forEach(function(ue){Ve.releaseProgram(ue)}),C.isShaderMaterial&&Ve.releaseShaderCache(C))}this.renderBufferDirect=function(C,Q,ue,de,$,we){Q===null&&(Q=Nt);const Le=$.isMesh&&$.matrixWorld.determinant()<0,He=aa(C,Q,ue,de,$);Ze.setMaterial(de,Le);let Ge=ue.index,st=1;if(de.wireframe===!0){if(Ge=ge.getWireframeAttribute(ue),Ge===void 0)return;st=2}const ot=ue.drawRange,Qe=ue.attributes.position;let dt=ot.start*st,At=(ot.start+ot.count)*st;we!==null&&(dt=Math.max(dt,we.start*st),At=Math.min(At,(we.start+we.count)*st)),Ge!==null?(dt=Math.max(dt,0),At=Math.min(At,Ge.count)):Qe!=null&&(dt=Math.max(dt,0),At=Math.min(At,Qe.count));const Ct=At-dt;if(Ct<0||Ct===1/0)return;ke.setup($,de,He,ue,Ge);let Bt,Mt=De;if(Ge!==null&&(Bt=pe.get(Ge),Mt=ct,Mt.setIndex(Bt)),$.isMesh)de.wireframe===!0?(Ze.setLineWidth(de.wireframeLinewidth*Lt()),Mt.setMode(X.LINES)):Mt.setMode(X.TRIANGLES);else if($.isLine){let tt=de.linewidth;tt===void 0&&(tt=1),Ze.setLineWidth(tt*Lt()),$.isLineSegments?Mt.setMode(X.LINES):$.isLineLoop?Mt.setMode(X.LINE_LOOP):Mt.setMode(X.LINE_STRIP)}else $.isPoints?Mt.setMode(X.POINTS):$.isSprite&&Mt.setMode(X.TRIANGLES);if($.isBatchedMesh)if($._multiDrawInstances!==null)Mt.renderMultiDrawInstances($._multiDrawStarts,$._multiDrawCounts,$._multiDrawCount,$._multiDrawInstances);else if(pt.get("WEBGL_multi_draw"))Mt.renderMultiDraw($._multiDrawStarts,$._multiDrawCounts,$._multiDrawCount);else{const tt=$._multiDrawStarts,Wt=$._multiDrawCounts,St=$._multiDrawCount,dn=Ge?pe.get(Ge).bytesPerElement:1,ri=be.get(de).currentProgram.getUniforms();for(let Tn=0;Tn<St;Tn++)ri.setValue(X,"_gl_DrawID",Tn),Mt.render(tt[Tn]/dn,Wt[Tn])}else if($.isInstancedMesh)Mt.renderInstances(dt,Ct,$.count);else if(ue.isInstancedBufferGeometry){const tt=ue._maxInstanceCount!==void 0?ue._maxInstanceCount:1/0,Wt=Math.min(ue.instanceCount,tt);Mt.renderInstances(dt,Ct,Wt)}else Mt.render(dt,Ct)};function Et(C,Q,ue){C.transparent===!0&&C.side===Mn&&C.forceSinglePass===!1?(C.side=On,C.needsUpdate=!0,cs(C,Q,ue),C.side=Rr,C.needsUpdate=!0,cs(C,Q,ue),C.side=Mn):cs(C,Q,ue)}this.compile=function(C,Q,ue=null){ue===null&&(ue=C),v=lt.get(ue),v.init(Q),D.push(v),ue.traverseVisible(function($){$.isLight&&$.layers.test(Q.layers)&&(v.pushLight($),$.castShadow&&v.pushShadow($))}),C!==ue&&C.traverseVisible(function($){$.isLight&&$.layers.test(Q.layers)&&(v.pushLight($),$.castShadow&&v.pushShadow($))}),v.setupLights();const de=new Set;return C.traverse(function($){if(!($.isMesh||$.isPoints||$.isLine||$.isSprite))return;const we=$.material;if(we)if(Array.isArray(we))for(let Le=0;Le<we.length;Le++){const He=we[Le];Et(He,ue,$),de.add(He)}else Et(we,ue,$),de.add(we)}),D.pop(),v=null,de},this.compileAsync=function(C,Q,ue=null){const de=this.compile(C,Q,ue);return new Promise($=>{function we(){if(de.forEach(function(Le){be.get(Le).currentProgram.isReady()&&de.delete(Le)}),de.size===0){$(C);return}setTimeout(we,10)}pt.get("KHR_parallel_shader_compile")!==null?we():setTimeout(we,10)})};let Nn=null;function wn(C){Nn&&Nn(C)}function ls(){Ai.stop()}function Zi(){Ai.start()}const Ai=new cg;Ai.setAnimationLoop(wn),typeof self<"u"&&Ai.setContext(self),this.setAnimationLoop=function(C){Nn=C,re.setAnimationLoop(C),C===null?Ai.stop():Ai.start()},re.addEventListener("sessionstart",ls),re.addEventListener("sessionend",Zi),this.render=function(C,Q){if(Q!==void 0&&Q.isCamera!==!0){console.error("THREE.WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(F===!0)return;if(C.matrixWorldAutoUpdate===!0&&C.updateMatrixWorld(),Q.parent===null&&Q.matrixWorldAutoUpdate===!0&&Q.updateMatrixWorld(),re.enabled===!0&&re.isPresenting===!0&&(re.cameraAutoUpdate===!0&&re.updateCamera(Q),Q=re.getCamera()),C.isScene===!0&&C.onBeforeRender(R,C,Q,j),v=lt.get(C,D.length),v.init(Q),D.push(v),Re.multiplyMatrices(Q.projectionMatrix,Q.matrixWorldInverse),ne.setFromProjectionMatrix(Re),Me=this.localClippingEnabled,fe=ye.init(this.clippingPlanes,Me),y=Fe.get(C,P.length),y.init(),P.push(y),re.enabled===!0&&re.isPresenting===!0){const we=R.xr.getDepthSensingMesh();we!==null&&Ci(we,Q,-1/0,R.sortObjects)}Ci(C,Q,0,R.sortObjects),y.finish(),R.sortObjects===!0&&y.sort(ae,se),gt=re.enabled===!1||re.isPresenting===!1||re.hasDepthSensing()===!1,gt&&Xe.addToRenderList(y,C),this.info.render.frame++,fe===!0&&ye.beginShadows();const ue=v.state.shadowsArray;Ce.render(ue,C,Q),fe===!0&&ye.endShadows(),this.info.autoReset===!0&&this.info.reset();const de=y.opaque,$=y.transmissive;if(v.setupLights(),Q.isArrayCamera){const we=Q.cameras;if($.length>0)for(let Le=0,He=we.length;Le<He;Le++){const Ge=we[Le];Dr(de,$,C,Ge)}gt&&Xe.render(C);for(let Le=0,He=we.length;Le<He;Le++){const Ge=we[Le];Lr(y,C,Ge,Ge.viewport)}}else $.length>0&&Dr(de,$,C,Q),gt&&Xe.render(C),Lr(y,C,Q);j!==null&&(L.updateMultisampleRenderTarget(j),L.updateRenderTargetMipmap(j)),C.isScene===!0&&C.onAfterRender(R,C,Q),ke.resetDefaultState(),N=-1,A=null,D.pop(),D.length>0?(v=D[D.length-1],fe===!0&&ye.setGlobalState(R.clippingPlanes,v.state.camera)):v=null,P.pop(),P.length>0?y=P[P.length-1]:y=null};function Ci(C,Q,ue,de){if(C.visible===!1)return;if(C.layers.test(Q.layers)){if(C.isGroup)ue=C.renderOrder;else if(C.isLOD)C.autoUpdate===!0&&C.update(Q);else if(C.isLight)v.pushLight(C),C.castShadow&&v.pushShadow(C);else if(C.isSprite){if(!C.frustumCulled||ne.intersectsSprite(C)){de&&et.setFromMatrixPosition(C.matrixWorld).applyMatrix4(Re);const Le=me.update(C),He=C.material;He.visible&&y.push(C,Le,He,ue,et.z,null)}}else if((C.isMesh||C.isLine||C.isPoints)&&(!C.frustumCulled||ne.intersectsObject(C))){const Le=me.update(C),He=C.material;if(de&&(C.boundingSphere!==void 0?(C.boundingSphere===null&&C.computeBoundingSphere(),et.copy(C.boundingSphere.center)):(Le.boundingSphere===null&&Le.computeBoundingSphere(),et.copy(Le.boundingSphere.center)),et.applyMatrix4(C.matrixWorld).applyMatrix4(Re)),Array.isArray(He)){const Ge=Le.groups;for(let st=0,ot=Ge.length;st<ot;st++){const Qe=Ge[st],dt=He[Qe.materialIndex];dt&&dt.visible&&y.push(C,Le,dt,ue,et.z,Qe)}}else He.visible&&y.push(C,Le,He,ue,et.z,null)}}const we=C.children;for(let Le=0,He=we.length;Le<He;Le++)Ci(we[Le],Q,ue,de)}function Lr(C,Q,ue,de){const $=C.opaque,we=C.transmissive,Le=C.transparent;v.setupLightsView(ue),fe===!0&&ye.setGlobalState(R.clippingPlanes,ue),de&&Ze.viewport(V.copy(de)),$.length>0&&Ji($,Q,ue),we.length>0&&Ji(we,Q,ue),Le.length>0&&Ji(Le,Q,ue),Ze.buffers.depth.setTest(!0),Ze.buffers.depth.setMask(!0),Ze.buffers.color.setMask(!0),Ze.setPolygonOffset(!1)}function Dr(C,Q,ue,de){if((ue.isScene===!0?ue.overrideMaterial:null)!==null)return;v.state.transmissionRenderTarget[de.id]===void 0&&(v.state.transmissionRenderTarget[de.id]=new as(1,1,{generateMipmaps:!0,type:pt.has("EXT_color_buffer_half_float")||pt.has("EXT_color_buffer_float")?na:Ki,minFilter:ss,samples:4,stencilBuffer:l,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:Pt.workingColorSpace}));const we=v.state.transmissionRenderTarget[de.id],Le=de.viewport||V;we.setSize(Le.z,Le.w);const He=R.getRenderTarget();R.setRenderTarget(we),R.getClearColor(ee),ce=R.getClearAlpha(),ce<1&&R.setClearColor(16777215,.5),R.clear(),gt&&Xe.render(ue);const Ge=R.toneMapping;R.toneMapping=Cr;const st=de.viewport;if(de.viewport!==void 0&&(de.viewport=void 0),v.setupLightsView(de),fe===!0&&ye.setGlobalState(R.clippingPlanes,de),Ji(C,ue,de),L.updateMultisampleRenderTarget(we),L.updateRenderTargetMipmap(we),pt.has("WEBGL_multisampled_render_to_texture")===!1){let ot=!1;for(let Qe=0,dt=Q.length;Qe<dt;Qe++){const At=Q[Qe],Ct=At.object,Bt=At.geometry,Mt=At.material,tt=At.group;if(Mt.side===Mn&&Ct.layers.test(de.layers)){const Wt=Mt.side;Mt.side=On,Mt.needsUpdate=!0,sa(Ct,ue,de,Bt,Mt,tt),Mt.side=Wt,Mt.needsUpdate=!0,ot=!0}}ot===!0&&(L.updateMultisampleRenderTarget(we),L.updateRenderTargetMipmap(we))}R.setRenderTarget(He),R.setClearColor(ee,ce),st!==void 0&&(de.viewport=st),R.toneMapping=Ge}function Ji(C,Q,ue){const de=Q.isScene===!0?Q.overrideMaterial:null;for(let $=0,we=C.length;$<we;$++){const Le=C[$],He=Le.object,Ge=Le.geometry,st=de===null?Le.material:de,ot=Le.group;He.layers.test(ue.layers)&&sa(He,Q,ue,Ge,st,ot)}}function sa(C,Q,ue,de,$,we){C.onBeforeRender(R,Q,ue,de,$,we),C.modelViewMatrix.multiplyMatrices(ue.matrixWorldInverse,C.matrixWorld),C.normalMatrix.getNormalMatrix(C.modelViewMatrix),$.onBeforeRender(R,Q,ue,de,C,we),$.transparent===!0&&$.side===Mn&&$.forceSinglePass===!1?($.side=On,$.needsUpdate=!0,R.renderBufferDirect(ue,Q,de,$,C,we),$.side=Rr,$.needsUpdate=!0,R.renderBufferDirect(ue,Q,de,$,C,we),$.side=Mn):R.renderBufferDirect(ue,Q,de,$,C,we),C.onAfterRender(R,Q,ue,de,$,we)}function cs(C,Q,ue){Q.isScene!==!0&&(Q=Nt);const de=be.get(C),$=v.state.lights,we=v.state.shadowsArray,Le=$.state.version,He=Ve.getParameters(C,$.state,we,Q,ue),Ge=Ve.getProgramCacheKey(He);let st=de.programs;de.environment=C.isMeshStandardMaterial?Q.environment:null,de.fog=Q.fog,de.envMap=(C.isMeshStandardMaterial?Z:b).get(C.envMap||de.environment),de.envMapRotation=de.environment!==null&&C.envMap===null?Q.environmentRotation:C.envMapRotation,st===void 0&&(C.addEventListener("dispose",ut),st=new Map,de.programs=st);let ot=st.get(Ge);if(ot!==void 0){if(de.currentProgram===ot&&de.lightsStateVersion===Le)return vi(C,He),ot}else He.uniforms=Ve.getUniforms(C),C.onBeforeCompile(He,R),ot=Ve.acquireProgram(He,Ge),st.set(Ge,ot),de.uniforms=He.uniforms;const Qe=de.uniforms;return(!C.isShaderMaterial&&!C.isRawShaderMaterial||C.clipping===!0)&&(Qe.clippingPlanes=ye.uniform),vi(C,He),de.needsLights=sc(C),de.lightsStateVersion=Le,de.needsLights&&(Qe.ambientLightColor.value=$.state.ambient,Qe.lightProbe.value=$.state.probe,Qe.directionalLights.value=$.state.directional,Qe.directionalLightShadows.value=$.state.directionalShadow,Qe.spotLights.value=$.state.spot,Qe.spotLightShadows.value=$.state.spotShadow,Qe.rectAreaLights.value=$.state.rectArea,Qe.ltc_1.value=$.state.rectAreaLTC1,Qe.ltc_2.value=$.state.rectAreaLTC2,Qe.pointLights.value=$.state.point,Qe.pointLightShadows.value=$.state.pointShadow,Qe.hemisphereLights.value=$.state.hemi,Qe.directionalShadowMap.value=$.state.directionalShadowMap,Qe.directionalShadowMatrix.value=$.state.directionalShadowMatrix,Qe.spotShadowMap.value=$.state.spotShadowMap,Qe.spotLightMatrix.value=$.state.spotLightMatrix,Qe.spotLightMap.value=$.state.spotLightMap,Qe.pointShadowMap.value=$.state.pointShadowMap,Qe.pointShadowMatrix.value=$.state.pointShadowMatrix),de.currentProgram=ot,de.uniformsList=null,ot}function oa(C){if(C.uniformsList===null){const Q=C.currentProgram.getUniforms();C.uniformsList=Yl.seqWithValue(Q.seq,C.uniforms)}return C.uniformsList}function vi(C,Q){const ue=be.get(C);ue.outputColorSpace=Q.outputColorSpace,ue.batching=Q.batching,ue.batchingColor=Q.batchingColor,ue.instancing=Q.instancing,ue.instancingColor=Q.instancingColor,ue.instancingMorph=Q.instancingMorph,ue.skinning=Q.skinning,ue.morphTargets=Q.morphTargets,ue.morphNormals=Q.morphNormals,ue.morphColors=Q.morphColors,ue.morphTargetsCount=Q.morphTargetsCount,ue.numClippingPlanes=Q.numClippingPlanes,ue.numIntersection=Q.numClipIntersection,ue.vertexAlphas=Q.vertexAlphas,ue.vertexTangents=Q.vertexTangents,ue.toneMapping=Q.toneMapping}function aa(C,Q,ue,de,$){Q.isScene!==!0&&(Q=Nt),L.resetTextureUnits();const we=Q.fog,Le=de.isMeshStandardMaterial?Q.environment:null,He=j===null?R.outputColorSpace:j.isXRRenderTarget===!0?j.texture.colorSpace:so,Ge=(de.isMeshStandardMaterial?Z:b).get(de.envMap||Le),st=de.vertexColors===!0&&!!ue.attributes.color&&ue.attributes.color.itemSize===4,ot=!!ue.attributes.tangent&&(!!de.normalMap||de.anisotropy>0),Qe=!!ue.morphAttributes.position,dt=!!ue.morphAttributes.normal,At=!!ue.morphAttributes.color;let Ct=Cr;de.toneMapped&&(j===null||j.isXRRenderTarget===!0)&&(Ct=R.toneMapping);const Bt=ue.morphAttributes.position||ue.morphAttributes.normal||ue.morphAttributes.color,Mt=Bt!==void 0?Bt.length:0,tt=be.get(de),Wt=v.state.lights;if(fe===!0&&(Me===!0||C!==A)){const qt=C===A&&de.id===N;ye.setState(de,C,qt)}let St=!1;de.version===tt.__version?(tt.needsLights&&tt.lightsStateVersion!==Wt.state.version||tt.outputColorSpace!==He||$.isBatchedMesh&&tt.batching===!1||!$.isBatchedMesh&&tt.batching===!0||$.isBatchedMesh&&tt.batchingColor===!0&&$.colorTexture===null||$.isBatchedMesh&&tt.batchingColor===!1&&$.colorTexture!==null||$.isInstancedMesh&&tt.instancing===!1||!$.isInstancedMesh&&tt.instancing===!0||$.isSkinnedMesh&&tt.skinning===!1||!$.isSkinnedMesh&&tt.skinning===!0||$.isInstancedMesh&&tt.instancingColor===!0&&$.instanceColor===null||$.isInstancedMesh&&tt.instancingColor===!1&&$.instanceColor!==null||$.isInstancedMesh&&tt.instancingMorph===!0&&$.morphTexture===null||$.isInstancedMesh&&tt.instancingMorph===!1&&$.morphTexture!==null||tt.envMap!==Ge||de.fog===!0&&tt.fog!==we||tt.numClippingPlanes!==void 0&&(tt.numClippingPlanes!==ye.numPlanes||tt.numIntersection!==ye.numIntersection)||tt.vertexAlphas!==st||tt.vertexTangents!==ot||tt.morphTargets!==Qe||tt.morphNormals!==dt||tt.morphColors!==At||tt.toneMapping!==Ct||tt.morphTargetsCount!==Mt)&&(St=!0):(St=!0,tt.__version=de.version);let dn=tt.currentProgram;St===!0&&(dn=cs(de,Q,$));let ri=!1,Tn=!1,Ir=!1;const Dt=dn.getUniforms(),bn=tt.uniforms;if(Ze.useProgram(dn.program)&&(ri=!0,Tn=!0,Ir=!0),de.id!==N&&(N=de.id,Tn=!0),ri||A!==C){Ze.buffers.depth.getReversed()?(xe.copy(C.projectionMatrix),iy(xe),ry(xe),Dt.setValue(X,"projectionMatrix",xe)):Dt.setValue(X,"projectionMatrix",C.projectionMatrix),Dt.setValue(X,"viewMatrix",C.matrixWorldInverse);const mn=Dt.map.cameraPosition;mn!==void 0&&mn.setValue(X,Oe.setFromMatrixPosition(C.matrixWorld)),ft.logarithmicDepthBuffer&&Dt.setValue(X,"logDepthBufFC",2/(Math.log(C.far+1)/Math.LN2)),(de.isMeshPhongMaterial||de.isMeshToonMaterial||de.isMeshLambertMaterial||de.isMeshBasicMaterial||de.isMeshStandardMaterial||de.isShaderMaterial)&&Dt.setValue(X,"isOrthographic",C.isOrthographicCamera===!0),A!==C&&(A=C,Tn=!0,Ir=!0)}if($.isSkinnedMesh){Dt.setOptional(X,$,"bindMatrix"),Dt.setOptional(X,$,"bindMatrixInverse");const qt=$.skeleton;qt&&(qt.boneTexture===null&&qt.computeBoneTexture(),Dt.setValue(X,"boneTexture",qt.boneTexture,L))}$.isBatchedMesh&&(Dt.setOptional(X,$,"batchingTexture"),Dt.setValue(X,"batchingTexture",$._matricesTexture,L),Dt.setOptional(X,$,"batchingIdTexture"),Dt.setValue(X,"batchingIdTexture",$._indirectTexture,L),Dt.setOptional(X,$,"batchingColorTexture"),$._colorsTexture!==null&&Dt.setValue(X,"batchingColorTexture",$._colorsTexture,L));const pn=ue.morphAttributes;if((pn.position!==void 0||pn.normal!==void 0||pn.color!==void 0)&&Je.update($,ue,dn),(Tn||tt.receiveShadow!==$.receiveShadow)&&(tt.receiveShadow=$.receiveShadow,Dt.setValue(X,"receiveShadow",$.receiveShadow)),de.isMeshGouraudMaterial&&de.envMap!==null&&(bn.envMap.value=Ge,bn.flipEnvMap.value=Ge.isCubeTexture&&Ge.isRenderTargetTexture===!1?-1:1),de.isMeshStandardMaterial&&de.envMap===null&&Q.environment!==null&&(bn.envMapIntensity.value=Q.environmentIntensity),Tn&&(Dt.setValue(X,"toneMappingExposure",R.toneMappingExposure),tt.needsLights&&la(bn,Ir),we&&de.fog===!0&&Ae.refreshFogUniforms(bn,we),Ae.refreshMaterialUniforms(bn,de,O,J,v.state.transmissionRenderTarget[C.id]),Yl.upload(X,oa(tt),bn,L)),de.isShaderMaterial&&de.uniformsNeedUpdate===!0&&(Yl.upload(X,oa(tt),bn,L),de.uniformsNeedUpdate=!1),de.isSpriteMaterial&&Dt.setValue(X,"center",$.center),Dt.setValue(X,"modelViewMatrix",$.modelViewMatrix),Dt.setValue(X,"normalMatrix",$.normalMatrix),Dt.setValue(X,"modelMatrix",$.matrixWorld),de.isShaderMaterial||de.isRawShaderMaterial){const qt=de.uniformsGroups;for(let mn=0,Ur=qt.length;mn<Ur;mn++){const _t=qt[mn];H.update(_t,dn),H.bind(_t,dn)}}return dn}function la(C,Q){C.ambientLightColor.needsUpdate=Q,C.lightProbe.needsUpdate=Q,C.directionalLights.needsUpdate=Q,C.directionalLightShadows.needsUpdate=Q,C.pointLights.needsUpdate=Q,C.pointLightShadows.needsUpdate=Q,C.spotLights.needsUpdate=Q,C.spotLightShadows.needsUpdate=Q,C.rectAreaLights.needsUpdate=Q,C.hemisphereLights.needsUpdate=Q}function sc(C){return C.isMeshLambertMaterial||C.isMeshToonMaterial||C.isMeshPhongMaterial||C.isMeshStandardMaterial||C.isShadowMaterial||C.isShaderMaterial&&C.lights===!0}this.getActiveCubeFace=function(){return I},this.getActiveMipmapLevel=function(){return k},this.getRenderTarget=function(){return j},this.setRenderTargetTextures=function(C,Q,ue){be.get(C.texture).__webglTexture=Q,be.get(C.depthTexture).__webglTexture=ue;const de=be.get(C);de.__hasExternalTextures=!0,de.__autoAllocateDepthBuffer=ue===void 0,de.__autoAllocateDepthBuffer||pt.has("WEBGL_multisampled_render_to_texture")===!0&&(console.warn("THREE.WebGLRenderer: Render-to-texture extension was disabled because an external texture was provided"),de.__useRenderToTexture=!1)},this.setRenderTargetFramebuffer=function(C,Q){const ue=be.get(C);ue.__webglFramebuffer=Q,ue.__useDefaultFramebuffer=Q===void 0},this.setRenderTarget=function(C,Q=0,ue=0){j=C,I=Q,k=ue;let de=!0,$=null,we=!1,Le=!1;if(C){const Ge=be.get(C);if(Ge.__useDefaultFramebuffer!==void 0)Ze.bindFramebuffer(X.FRAMEBUFFER,null),de=!1;else if(Ge.__webglFramebuffer===void 0)L.setupRenderTarget(C);else if(Ge.__hasExternalTextures)L.rebindTextures(C,be.get(C.texture).__webglTexture,be.get(C.depthTexture).__webglTexture);else if(C.depthBuffer){const Qe=C.depthTexture;if(Ge.__boundDepthTexture!==Qe){if(Qe!==null&&be.has(Qe)&&(C.width!==Qe.image.width||C.height!==Qe.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");L.setupDepthRenderbuffer(C)}}const st=C.texture;(st.isData3DTexture||st.isDataArrayTexture||st.isCompressedArrayTexture)&&(Le=!0);const ot=be.get(C).__webglFramebuffer;C.isWebGLCubeRenderTarget?(Array.isArray(ot[Q])?$=ot[Q][ue]:$=ot[Q],we=!0):C.samples>0&&L.useMultisampledRTT(C)===!1?$=be.get(C).__webglMultisampledFramebuffer:Array.isArray(ot)?$=ot[ue]:$=ot,V.copy(C.viewport),B.copy(C.scissor),Y=C.scissorTest}else V.copy(z).multiplyScalar(O).floor(),B.copy(oe).multiplyScalar(O).floor(),Y=Ne;if(Ze.bindFramebuffer(X.FRAMEBUFFER,$)&&de&&Ze.drawBuffers(C,$),Ze.viewport(V),Ze.scissor(B),Ze.setScissorTest(Y),we){const Ge=be.get(C.texture);X.framebufferTexture2D(X.FRAMEBUFFER,X.COLOR_ATTACHMENT0,X.TEXTURE_CUBE_MAP_POSITIVE_X+Q,Ge.__webglTexture,ue)}else if(Le){const Ge=be.get(C.texture),st=Q||0;X.framebufferTextureLayer(X.FRAMEBUFFER,X.COLOR_ATTACHMENT0,Ge.__webglTexture,ue||0,st)}N=-1},this.readRenderTargetPixels=function(C,Q,ue,de,$,we,Le){if(!(C&&C.isWebGLRenderTarget)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let He=be.get(C).__webglFramebuffer;if(C.isWebGLCubeRenderTarget&&Le!==void 0&&(He=He[Le]),He){Ze.bindFramebuffer(X.FRAMEBUFFER,He);try{const Ge=C.texture,st=Ge.format,ot=Ge.type;if(!ft.textureFormatReadable(st)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!ft.textureTypeReadable(ot)){console.error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}Q>=0&&Q<=C.width-de&&ue>=0&&ue<=C.height-$&&X.readPixels(Q,ue,de,$,Be.convert(st),Be.convert(ot),we)}finally{const Ge=j!==null?be.get(j).__webglFramebuffer:null;Ze.bindFramebuffer(X.FRAMEBUFFER,Ge)}}},this.readRenderTargetPixelsAsync=async function(C,Q,ue,de,$,we,Le){if(!(C&&C.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let He=be.get(C).__webglFramebuffer;if(C.isWebGLCubeRenderTarget&&Le!==void 0&&(He=He[Le]),He){const Ge=C.texture,st=Ge.format,ot=Ge.type;if(!ft.textureFormatReadable(st))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!ft.textureTypeReadable(ot))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");if(Q>=0&&Q<=C.width-de&&ue>=0&&ue<=C.height-$){Ze.bindFramebuffer(X.FRAMEBUFFER,He);const Qe=X.createBuffer();X.bindBuffer(X.PIXEL_PACK_BUFFER,Qe),X.bufferData(X.PIXEL_PACK_BUFFER,we.byteLength,X.STREAM_READ),X.readPixels(Q,ue,de,$,Be.convert(st),Be.convert(ot),0);const dt=j!==null?be.get(j).__webglFramebuffer:null;Ze.bindFramebuffer(X.FRAMEBUFFER,dt);const At=X.fenceSync(X.SYNC_GPU_COMMANDS_COMPLETE,0);return X.flush(),await ny(X,At,4),X.bindBuffer(X.PIXEL_PACK_BUFFER,Qe),X.getBufferSubData(X.PIXEL_PACK_BUFFER,0,we),X.deleteBuffer(Qe),X.deleteSync(At),we}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")}},this.copyFramebufferToTexture=function(C,Q=null,ue=0){C.isTexture!==!0&&(Ys("WebGLRenderer: copyFramebufferToTexture function signature has changed."),Q=arguments[0]||null,C=arguments[1]);const de=Math.pow(2,-ue),$=Math.floor(C.image.width*de),we=Math.floor(C.image.height*de),Le=Q!==null?Q.x:0,He=Q!==null?Q.y:0;L.setTexture2D(C,0),X.copyTexSubImage2D(X.TEXTURE_2D,ue,0,0,Le,He,$,we),Ze.unbindTexture()};const ca=X.createFramebuffer(),ua=X.createFramebuffer();this.copyTextureToTexture=function(C,Q,ue=null,de=null,$=0,we=null){C.isTexture!==!0&&(Ys("WebGLRenderer: copyTextureToTexture function signature has changed."),de=arguments[0]||null,C=arguments[1],Q=arguments[2],we=arguments[3]||0,ue=null),we===null&&($!==0?(Ys("WebGLRenderer: copyTextureToTexture function signature has changed to support src and dst mipmap levels."),we=$,$=0):we=0);let Le,He,Ge,st,ot,Qe,dt,At,Ct;const Bt=C.isCompressedTexture?C.mipmaps[we]:C.image;if(ue!==null)Le=ue.max.x-ue.min.x,He=ue.max.y-ue.min.y,Ge=ue.isBox3?ue.max.z-ue.min.z:1,st=ue.min.x,ot=ue.min.y,Qe=ue.isBox3?ue.min.z:0;else{const pn=Math.pow(2,-$);Le=Math.floor(Bt.width*pn),He=Math.floor(Bt.height*pn),C.isDataArrayTexture?Ge=Bt.depth:C.isData3DTexture?Ge=Math.floor(Bt.depth*pn):Ge=1,st=0,ot=0,Qe=0}de!==null?(dt=de.x,At=de.y,Ct=de.z):(dt=0,At=0,Ct=0);const Mt=Be.convert(Q.format),tt=Be.convert(Q.type);let Wt;Q.isData3DTexture?(L.setTexture3D(Q,0),Wt=X.TEXTURE_3D):Q.isDataArrayTexture||Q.isCompressedArrayTexture?(L.setTexture2DArray(Q,0),Wt=X.TEXTURE_2D_ARRAY):(L.setTexture2D(Q,0),Wt=X.TEXTURE_2D),X.pixelStorei(X.UNPACK_FLIP_Y_WEBGL,Q.flipY),X.pixelStorei(X.UNPACK_PREMULTIPLY_ALPHA_WEBGL,Q.premultiplyAlpha),X.pixelStorei(X.UNPACK_ALIGNMENT,Q.unpackAlignment);const St=X.getParameter(X.UNPACK_ROW_LENGTH),dn=X.getParameter(X.UNPACK_IMAGE_HEIGHT),ri=X.getParameter(X.UNPACK_SKIP_PIXELS),Tn=X.getParameter(X.UNPACK_SKIP_ROWS),Ir=X.getParameter(X.UNPACK_SKIP_IMAGES);X.pixelStorei(X.UNPACK_ROW_LENGTH,Bt.width),X.pixelStorei(X.UNPACK_IMAGE_HEIGHT,Bt.height),X.pixelStorei(X.UNPACK_SKIP_PIXELS,st),X.pixelStorei(X.UNPACK_SKIP_ROWS,ot),X.pixelStorei(X.UNPACK_SKIP_IMAGES,Qe);const Dt=C.isDataArrayTexture||C.isData3DTexture,bn=Q.isDataArrayTexture||Q.isData3DTexture;if(C.isDepthTexture){const pn=be.get(C),qt=be.get(Q),mn=be.get(pn.__renderTarget),Ur=be.get(qt.__renderTarget);Ze.bindFramebuffer(X.READ_FRAMEBUFFER,mn.__webglFramebuffer),Ze.bindFramebuffer(X.DRAW_FRAMEBUFFER,Ur.__webglFramebuffer);for(let _t=0;_t<Ge;_t++)Dt&&(X.framebufferTextureLayer(X.READ_FRAMEBUFFER,X.COLOR_ATTACHMENT0,be.get(C).__webglTexture,$,Qe+_t),X.framebufferTextureLayer(X.DRAW_FRAMEBUFFER,X.COLOR_ATTACHMENT0,be.get(Q).__webglTexture,we,Ct+_t)),X.blitFramebuffer(st,ot,Le,He,dt,At,Le,He,X.DEPTH_BUFFER_BIT,X.NEAREST);Ze.bindFramebuffer(X.READ_FRAMEBUFFER,null),Ze.bindFramebuffer(X.DRAW_FRAMEBUFFER,null)}else if($!==0||C.isRenderTargetTexture||be.has(C)){const pn=be.get(C),qt=be.get(Q);Ze.bindFramebuffer(X.READ_FRAMEBUFFER,ca),Ze.bindFramebuffer(X.DRAW_FRAMEBUFFER,ua);for(let mn=0;mn<Ge;mn++)Dt?X.framebufferTextureLayer(X.READ_FRAMEBUFFER,X.COLOR_ATTACHMENT0,pn.__webglTexture,$,Qe+mn):X.framebufferTexture2D(X.READ_FRAMEBUFFER,X.COLOR_ATTACHMENT0,X.TEXTURE_2D,pn.__webglTexture,$),bn?X.framebufferTextureLayer(X.DRAW_FRAMEBUFFER,X.COLOR_ATTACHMENT0,qt.__webglTexture,we,Ct+mn):X.framebufferTexture2D(X.DRAW_FRAMEBUFFER,X.COLOR_ATTACHMENT0,X.TEXTURE_2D,qt.__webglTexture,we),$!==0?X.blitFramebuffer(st,ot,Le,He,dt,At,Le,He,X.COLOR_BUFFER_BIT,X.NEAREST):bn?X.copyTexSubImage3D(Wt,we,dt,At,Ct+mn,st,ot,Le,He):X.copyTexSubImage2D(Wt,we,dt,At,st,ot,Le,He);Ze.bindFramebuffer(X.READ_FRAMEBUFFER,null),Ze.bindFramebuffer(X.DRAW_FRAMEBUFFER,null)}else bn?C.isDataTexture||C.isData3DTexture?X.texSubImage3D(Wt,we,dt,At,Ct,Le,He,Ge,Mt,tt,Bt.data):Q.isCompressedArrayTexture?X.compressedTexSubImage3D(Wt,we,dt,At,Ct,Le,He,Ge,Mt,Bt.data):X.texSubImage3D(Wt,we,dt,At,Ct,Le,He,Ge,Mt,tt,Bt):C.isDataTexture?X.texSubImage2D(X.TEXTURE_2D,we,dt,At,Le,He,Mt,tt,Bt.data):C.isCompressedTexture?X.compressedTexSubImage2D(X.TEXTURE_2D,we,dt,At,Bt.width,Bt.height,Mt,Bt.data):X.texSubImage2D(X.TEXTURE_2D,we,dt,At,Le,He,Mt,tt,Bt);X.pixelStorei(X.UNPACK_ROW_LENGTH,St),X.pixelStorei(X.UNPACK_IMAGE_HEIGHT,dn),X.pixelStorei(X.UNPACK_SKIP_PIXELS,ri),X.pixelStorei(X.UNPACK_SKIP_ROWS,Tn),X.pixelStorei(X.UNPACK_SKIP_IMAGES,Ir),we===0&&Q.generateMipmaps&&X.generateMipmap(Wt),Ze.unbindTexture()},this.copyTextureToTexture3D=function(C,Q,ue=null,de=null,$=0){return C.isTexture!==!0&&(Ys("WebGLRenderer: copyTextureToTexture3D function signature has changed."),ue=arguments[0]||null,de=arguments[1]||null,C=arguments[2],Q=arguments[3],$=arguments[4]||0),Ys('WebGLRenderer: copyTextureToTexture3D function has been deprecated. Use "copyTextureToTexture" instead.'),this.copyTextureToTexture(C,Q,ue,de,$)},this.initRenderTarget=function(C){be.get(C).__webglFramebuffer===void 0&&L.setupRenderTarget(C)},this.initTexture=function(C){C.isCubeTexture?L.setTextureCube(C,0):C.isData3DTexture?L.setTexture3D(C,0):C.isDataArrayTexture||C.isCompressedArrayTexture?L.setTexture2DArray(C,0):L.setTexture2D(C,0),Ze.unbindTexture()},this.resetState=function(){I=0,k=0,j=null,Ze.reset(),ke.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return Xi}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const t=this.getContext();t.drawingBufferColorspace=Pt._getDrawingBufferColorSpace(e),t.unpackColorSpace=Pt._getUnpackColorSpace()}}const Xn={chase:{yaw:0,pitch:.34,dist:14.5,targetZ:9.5,targetY:.6,label:"Chase"},radar:{yaw:0,pitch:1.46,dist:27,targetZ:14,targetY:0,label:"Radar"},cockpit:{yaw:0,pitch:.14,dist:5.5,targetZ:13,targetY:1.35,label:"Cockpit"},iso:{yaw:.56,pitch:.52,dist:21,targetZ:11,targetY:.4,label:"Isometric"}};function Fw(){const s=new Yi,e=new mi(1.92,.58,4.35),t=new ji({color:988970,metalness:.78,roughness:.24,emissive:536393,emissiveIntensity:.25}),r=new Tt(e,t);r.position.set(0,.52,0),s.add(r);const a=new uf(e),l=new ni({color:3718648,transparent:!0,opacity:.65}),u=new Ql(a,l);u.position.copy(r.position),s.add(u);const d=new mi(1.56,.5,2.2),h=new ji({color:1976635,metalness:.9,roughness:.12,transparent:!0,opacity:.88}),p=new Tt(d,h);p.position.set(0,1,-.18),s.add(p);const g=new Ql(new uf(d),new ni({color:6809849,transparent:!0,opacity:.45}));g.position.copy(p.position),s.add(g);const x=new Tt(new qi(.18,.22,.14,16),new En({color:2282478}));x.position.set(0,1.32,.15),s.add(x);const _=new Tt(new mi(1.74,.08,.08),new En({color:6809849}));_.position.set(0,.62,2.18),s.add(_);const S=new En({color:15680580}),E=new Tt(new mi(1.76,.11,.08),S);E.position.set(0,.64,-2.18),s.add(E);const w=new qi(.32,.32,.22,16);w.rotateZ(Math.PI/2);const y=new ji({color:132631,roughness:.7});[[-.95,.32,1.32],[.95,.32,1.32],[-.95,.32,-1.32],[.95,.32,-1.32]].forEach(([j,N,A])=>{const V=new Tt(w,y);V.position.set(j,N,A),s.add(V)});const v=new Cf(2.6,13.5,24,1,!0);v.rotateX(-Math.PI/2);const P=new En({color:3718648,transparent:!0,opacity:.06,side:Mn,depthWrite:!1}),D=new Tt(v,P);D.position.set(-.68,.45,8.8);const R=D.clone();R.position.x=.68,s.add(D,R);const F=new Nr(2.55,16);F.rotateX(-Math.PI/2);const I=new En({color:1096065,transparent:!0,opacity:.14,side:Mn,depthWrite:!1}),k=new Tt(F,I);return k.position.set(0,.03,10.3),s.add(k),{group:s,brakeMat:S,corridorMat:I}}function kw(s,e){const t=new Yi,r=s.risk>=72,a=s.risk>=48;if(s.kind==="person"){const u=r?16007006:a?16498468:3718648,d=new Tt(new Af(.28,.85,6,12),new ji({color:u,emissive:u,emissiveIntensity:r?.65:.3,roughness:.3}));d.position.y=.82,t.add(d);const h=new Tt(new tc(.2,12,12),new ji({color:14870768,emissive:u,emissiveIntensity:.35}));h.position.y=1.62,t.add(h);const p=new Tt(new ec(.55,r?1.15:.78,28),new En({color:u,transparent:!0,opacity:r?.72:.4,side:Mn,depthWrite:!1}));p.rotation.x=-Math.PI/2,p.position.y=.04,p.name="pulseRing",t.add(p)}else if(s.kind==="vehicle"){const u=s.label.toLowerCase();let d=[1.9,1.45,4.3];u==="bus"?d=[2.55,3.05,9.6]:u==="truck"?d=[2.45,2.75,7.2]:(u==="motorcycle"||u==="bicycle")&&(d=[.85,1.25,2.1]);const h=r?16007006:s.intent==="APPROACHING"?16096779:e?2282478:3462041,p=new mi(d[0],d[1],d[2]),g=new ji({color:h,transparent:!0,opacity:.24,emissive:h,emissiveIntensity:.25,roughness:.2,metalness:.4}),x=new Tt(p,g);x.position.y=d[1]/2+.08,t.add(x);const _=new Ql(new uf(p),new ni({color:h,transparent:!0,opacity:.95}));_.position.copy(x.position),t.add(_);const S=new Tt(new Nr(d[0]+.35,d[2]+.35),new En({color:h,transparent:!0,opacity:.16,side:Mn,depthWrite:!1}));S.rotation.x=-Math.PI/2,S.position.y=.03,t.add(S)}else if(s.kind==="traffic_light"){const u=s.label.toUpperCase(),d=u==="RED"?16007006:u==="YELLOW"?16498468:u==="GREEN"?2278750:9741240,h=new Tt(new qi(.08,.1,4.6,8),new ji({color:3359061}));h.position.y=2.3,t.add(h);const p=new Tt(new mi(.55,1.35,.42),new ji({color:988970}));p.position.y=4.6,t.add(p);const g=new Tt(new tc(.24,14,14),new En({color:d}));g.position.set(0,u==="RED"?4.95:u==="GREEN"?4.25:4.6,-.22),t.add(g)}else{const u=s.label.includes("STOP")||s.label.includes("NO ENTRY"),d=u?16007006:3718648,h=new Tt(new qi(.06,.06,2.8,8),new ji({color:4674921}));h.position.y=1.4,t.add(h);const p=new Tt(new qi(.46,.46,.08,u?8:4),new En({color:d}));p.rotation.x=Math.PI/2,p.position.y=2.95,t.add(p)}const l=Math.hypot(s.vx,s.vz);if((s.kind==="person"||s.kind==="vehicle")&&l>.35){const u=new K(s.vx,0,s.vz).normalize(),d=Math.min(6.5,Math.max(1.4,l*.9)),h=r?16007006:2282478,p=new Jy(u,new K(0,.32,0),d,h,.65,.42);t.add(p)}if(e){const u=new Tt(new ec(1.5,1.72,32),new En({color:16777215,transparent:!0,opacity:.9,side:Mn}));u.rotation.x=-Math.PI/2,u.position.y=.08,t.add(u)}return t}const x0=({telemetry:s,selectedEntityId:e,onSelectEntity:t,compact:r=!1})=>{var D,R;const a=$e.useRef(null),l=$e.useRef(s),u=$e.useRef(e),[d,h]=$e.useState("chase"),[p,g]=$e.useState(!0),[x,_]=$e.useState(!0),[S,E]=$e.useState([]),w=$e.useRef(p),y=$e.useRef(x),v=$e.useRef({yaw:Xn.chase.yaw,pitch:Xn.chase.pitch,dist:Xn.chase.dist,targetZ:Xn.chase.targetZ,targetY:Xn.chase.targetY,desiredYaw:Xn.chase.yaw,desiredPitch:Xn.chase.pitch,desiredDist:Xn.chase.dist,desiredTargetZ:Xn.chase.targetZ,desiredTargetY:Xn.chase.targetY,dragging:!1,lastX:0,lastY:0});$e.useEffect(()=>{l.current=s},[s]),$e.useEffect(()=>{u.current=e},[e]),$e.useEffect(()=>{w.current=p},[p]),$e.useEffect(()=>{y.current=x},[x]);const P=F=>{h(F);const I=Xn[F];v.current.desiredYaw=I.yaw,v.current.desiredPitch=I.pitch,v.current.desiredDist=I.dist,v.current.desiredTargetZ=I.targetZ,v.current.desiredTargetY=I.targetY};return $e.useEffect(()=>{const F=a.current;if(!F)return;const I=new Ay;I.background=new yt(263951),I.fog=new Mf(263951,.017);const k=new ti(52,Math.max(1,F.clientWidth)/Math.max(1,F.clientHeight),.2,160),j=new Uw({antialias:!0,powerPreference:"high-performance"});j.setPixelRatio(Math.min(window.devicePixelRatio,2)),j.setSize(F.clientWidth,F.clientHeight),F.appendChild(j.domElement);const N=new $y(9741240,.85),A=new jm(3718648,1.35);A.position.set(10,24,6);const V=new jm(11032055,.65);V.position.set(-14,12,-10),I.add(N,A,V);const B=new Zy(90,45,1461859,988970);B.position.set(0,0,22),I.add(B),[10,20,30].forEach(be=>{const L=[];for(let pe=-Math.PI*.42;pe<=Math.PI*.42;pe+=.08)L.push(new K(Math.sin(pe)*be,.02,Math.cos(pe)*be));const b=new Yt().setFromPoints(L),Z=new Tr(b,new ni({color:1981023,transparent:!0,opacity:.65}));I.add(Z)});const Y=new Yi,ee=new Nr(.14,1.8);ee.rotateX(-Math.PI/2);const ce=new En({color:3359061,transparent:!0,opacity:.65,side:Mn});for(let be=0;be<46;be+=4.6){const L=new Tt(ee,ce);L.position.set(-3.7,.015,be);const b=new Tt(ee,ce);b.position.set(3.7,.015,be),Y.add(L,b)}I.add(Y);const{group:W,brakeMat:J,corridorMat:O}=Fw();I.add(W);const ae=new Yi;I.add(ae);const se=new Yi;I.add(se);const z=28,oe=16,Ne=new Nr(24,34,z-1,oe-1);Ne.rotateX(-Math.PI/2);const ne=new En({color:9133302,wireframe:!0,transparent:!0,opacity:.22,depthWrite:!1}),fe=new Tt(Ne,ne);fe.position.set(0,.05,22),I.add(fe);const Me=new Map;let xe="",Re=-1,Oe=0;const et=be=>{v.current.dragging=!0,v.current.lastX=be.clientX,v.current.lastY=be.clientY},Nt=be=>{if(!v.current.dragging)return;const L=be.clientX-v.current.lastX,b=be.clientY-v.current.lastY;v.current.lastX=be.clientX,v.current.lastY=be.clientY,v.current.desiredYaw=Vu.clamp(v.current.desiredYaw-L*.006,-1.5,1.5),v.current.desiredPitch=Vu.clamp(v.current.desiredPitch+b*.005,.1,1.48)},gt=()=>{v.current.dragging=!1},Lt=be=>{be.preventDefault(),v.current.desiredDist=Vu.clamp(v.current.desiredDist+be.deltaY*.012,6,38)},X=j.domElement;X.addEventListener("pointerdown",et),window.addEventListener("pointermove",Nt),window.addEventListener("pointerup",gt),X.addEventListener("wheel",Lt,{passive:!1});const sn=new ResizeObserver(()=>{if(!F)return;const be=Math.max(1,F.clientWidth),L=Math.max(1,F.clientHeight);k.aspect=be/L,k.updateProjectionMatrix(),j.setSize(be,L)});sn.observe(F);let pt=0;const ft=new Ky,Ze=be=>{var ye;for(;ae.children.length>0;){const Ce=ae.children.pop();Ce.geometry&&Ce.geometry.dispose()}const L=be.lanes;if(!L||!L.ok||L.left_curve.length<4||L.right_curve.length<4){const Ce=[new K(-1.85,.04,1.5),new K(-1.85,.04,34)],Xe=[new K(1.85,.04,1.5),new K(1.85,.04,34)];ae.add(new Tr(new Yt().setFromPoints(Ce),new ni({color:3718648,transparent:!0,opacity:.3})),new Tr(new Yt().setFromPoints(Xe),new ni({color:3718648,transparent:!0,opacity:.3})));return}const b=([Ce,Xe])=>{const Je=(Ce-.5)*7.2,De=2+(1-Xe)*32;return new K(Je,.06,De)},Z=L.left_curve.map(b),pe=L.right_curve.map(b),ge=L.center_curve.map(b),me=[],Ve=Math.min(Z.length,pe.length);for(let Ce=0;Ce<Ve-1;Ce++){const Xe=Z[Ce],Je=pe[Ce],De=Z[Ce+1],ct=pe[Ce+1];me.push(Xe.x,.04,Xe.z,Je.x,.04,Je.z,De.x,.04,De.z),me.push(Je.x,.04,Je.z,ct.x,.04,ct.z,De.x,.04,De.z)}const Ae=new Yt;Ae.setAttribute("position",new Ft(me,3));const Fe=(ye=be.situation)==null?void 0:ye.alert_level,lt=Fe==="CRITICAL_AEB"?16007006:Fe==="WARNING"?16096779:440020;ae.add(new Tt(Ae,new En({color:lt,transparent:!0,opacity:.16,side:Mn,depthWrite:!1}))),ae.add(new Tr(new Yt().setFromPoints(Z),new ni({color:3718648})),new Tr(new Yt().setFromPoints(pe),new ni({color:8490232})),new Tr(new Yt().setFromPoints(ge),new ni({color:3462041,transparent:!0,opacity:.85})))},bt=()=>{var ye,Ce,Xe,Je,De,ct;pt=requestAnimationFrame(bt);const be=Math.min(.05,ft.getDelta()),L=ft.elapsedTime,b=l.current,Z=v.current;Z.yaw+=(Z.desiredYaw-Z.yaw)*.1,Z.pitch+=(Z.desiredPitch-Z.pitch)*.1,Z.dist+=(Z.desiredDist-Z.dist)*.1,Z.targetZ+=(Z.desiredTargetZ-Z.targetZ)*.1,Z.targetY+=(Z.desiredTargetY-Z.targetY)*.1;const pe=Math.sin(Z.yaw)*Math.cos(Z.pitch)*Z.dist,ge=Math.max(.8,Math.sin(Z.pitch)*Z.dist),me=Z.targetZ-Math.cos(Z.yaw)*Math.cos(Z.pitch)*Z.dist;k.position.set(pe,ge,me),k.lookAt(0,Z.targetY,Z.targetZ+4),b!=null&&b.playing&&Y.children.forEach(Be=>{Be.position.z-=be*11.5,Be.position.z<-2&&(Be.position.z+=46)});const Ve=((ye=b==null?void 0:b.situation)==null?void 0:ye.alert_level)||"NOMINAL";if(Ve==="CRITICAL_AEB"){const Be=.5+.5*Math.sin(L*16);J.color.setHex(Be>.35?16719426:10033947),O.color.setHex(16007006),O.opacity=.22+.16*Be}else Ve==="WARNING"?(J.color.setHex(16096779),O.color.setHex(16498468),O.opacity=.2):Ve==="ADVISORY"?(J.color.setHex(10033947),O.color.setHex(3718648),O.opacity=.15):(J.color.setHex(8330525),O.color.setHex(1096065),O.opacity=.13);if(fe.visible=w.current&&!!((Xe=(Ce=b==null?void 0:b.depth)==null?void 0:Ce.relief_grid)!=null&&Xe.length),fe.visible&&((Je=b==null?void 0:b.depth)!=null&&Je.relief_grid)){const Be=b.depth.relief_grid,ke=Ne.attributes.position,H=Be.length,Ee=((De=Be[0])==null?void 0:De.length)||0;if(H===oe&&Ee===z){for(let re=0;re<oe;re++)for(let he=0;he<z;he++){const Pe=re*z+he,Ie=Be[oe-1-re][he];ke.setY(Pe,Math.max(0,(Ie-.38)*3.8))}ke.needsUpdate=!0}}if(b&&b.ready&&b.frame_seq!==Re){Re=b.frame_seq??-1,Ze(b);const Be=((ct=b.situation)==null?void 0:ct.agents_3d)||[],ke=Be.map(H=>`${H.id}:${H.label}:${H.intent}:${Math.round(H.risk/15)}`).join("|")+`|sel:${u.current||""}`;if(ke!==xe){for(xe=ke;se.children.length>0;)se.remove(se.children[0]);for(const H of Be){const Ee=kw(H,u.current===H.id);Ee.userData={agent:H};const re=Me.get(H.id)||{x:H.x,z:H.z};Ee.position.set(re.x,0,re.z),se.add(Ee)}}else{const H=new Map(Be.map(Ee=>[Ee.id,Ee]));se.children.forEach(Ee=>{const re=Ee.userData.agent;re&&H.has(re.id)&&(Ee.userData.agent=H.get(re.id))})}}const Ae=[],Fe=F.clientWidth,lt=F.clientHeight;if(se.children.forEach(Be=>{const ke=Be.userData.agent;if(!ke)return;const H=Me.get(ke.id)||{x:ke.x,z:ke.z};H.x+=(ke.x-H.x)*.24,H.z+=(ke.z-H.z)*.24,Me.set(ke.id,H),Be.position.set(H.x,0,H.z);const Ee=Be.getObjectByName("pulseRing");if(Ee&&ke.risk>=50){const re=1+.22*Math.sin(L*9);Ee.scale.set(re,re,1)}if(y.current){const re=new K(H.x,ke.kind==="traffic_light"?5.6:ke.kind==="sign"?3.8:ke.kind==="person"?2.2:2.5,H.z);if(re.project(k),re.z<1&&re.z>-1){const he=(re.x*.5+.5)*Fe,Pe=(-re.y*.5+.5)*lt;he>24&&he<Fe-24&&Pe>24&&Pe<lt-24&&Ae.push({id:ke.id,label:ke.kind==="person"?`${ke.id} · ${ke.intent!=="UNKNOWN"?ke.intent:ke.dist}`:ke.kind==="vehicle"?`${ke.id} ${ke.label.toUpperCase()}`:`${ke.id} · ${ke.label}`,sub:`${ke.z.toFixed(1)}m · ${ke.dist}`,x:he,y:Pe,risk:ke.risk,kind:ke.kind,selected:u.current===ke.id})}}}),Oe++,Oe%3===0){Ae.sort((ke,H)=>Number(H.selected)-Number(ke.selected)||H.risk-ke.risk);const Be=[];for(const ke of Ae)!Be.some(Ee=>Math.abs(Ee.x-ke.x)<88&&Math.abs(Ee.y-ke.y)<26)&&Be.length<9&&Be.push(ke);E(Be)}j.render(I,k)};return bt(),()=>{cancelAnimationFrame(pt),sn.disconnect(),X.removeEventListener("pointerdown",et),window.removeEventListener("pointermove",Nt),window.removeEventListener("pointerup",gt),X.removeEventListener("wheel",Lt),j.dispose(),X.parentElement===F&&F.removeChild(X)}},[]),M.jsxs("div",{className:"relative w-full h-full overflow-hidden rounded-xl glass-panel select-none",children:[M.jsx("div",{ref:a,className:"w-full h-full cursor-grab active:cursor-grabbing"}),x&&M.jsx("div",{className:"pointer-events-none absolute inset-0 overflow-hidden",children:S.map(F=>{const I=F.risk>=72?"border-rose-400/80 bg-rose-950/85 text-rose-100 shadow-glowRed":F.risk>=48?"border-amber-400/80 bg-amber-950/80 text-amber-100":F.selected?"border-white bg-cyan-950/90 text-white":"border-cyan-400/40 bg-obsidian-950/80 text-cyan-100";return M.jsxs("button",{onClick:k=>{k.stopPropagation(),t(F.selected?null:F.id)},style:{left:`${F.x}px`,top:`${F.y}px`},className:`pointer-events-auto absolute -translate-x-1/2 -translate-y-full px-1.5 py-0.5 rounded border text-[10px] font-mono leading-tight backdrop-blur-md transition-colors ${I}`,children:[M.jsx("div",{className:"font-semibold whitespace-nowrap",children:F.label}),!r&&M.jsx("div",{className:"text-[9px] opacity-75",children:F.sub})]},F.id)})}),M.jsxs("div",{className:"absolute top-2 left-2 right-2 flex items-center justify-between gap-2 pointer-events-none z-10",children:[M.jsxs("div",{className:"flex items-center gap-1.5 min-w-0",children:[M.jsxs("div",{className:"px-2 py-1 rounded-lg bg-obsidian-950/85 border border-cyan-500/30 backdrop-blur-md flex items-center gap-1.5 shrink-0",children:[M.jsx(T0,{className:"w-3.5 h-3.5 text-cyan-400 shrink-0"}),M.jsx("span",{className:"text-[10px] font-semibold tracking-wider text-cyan-100 uppercase whitespace-nowrap",children:r?"3D World":"3D Tactical World"})]}),!r&&((D=s==null?void 0:s.lanes)==null?void 0:D.ok)&&M.jsxs("div",{className:"px-2 py-1 rounded-lg bg-obsidian-950/75 border border-emerald-500/30 text-[10px] font-mono text-emerald-300 backdrop-blur-md whitespace-nowrap",children:["OFFSET ",s.lanes.lateral_offset_m>=0?"+":"",s.lanes.lateral_offset_m.toFixed(2),"m · R=",s.lanes.curvature_radius_m>2500?"STRAIGHT":`${Math.round(s.lanes.curvature_radius_m)}m`]})]}),M.jsxs("div",{className:"flex items-center gap-1 pointer-events-auto shrink-0",children:[M.jsx("div",{className:"flex items-center bg-obsidian-950/85 border border-slate-700/60 rounded-lg p-0.5 backdrop-blur-md",children:Object.keys(Xn).map(F=>M.jsx("button",{type:"button",onClick:()=>P(F),className:`px-1.5 py-0.5 rounded text-[10px] font-medium transition-all ${d===F?"bg-cyan-500/25 text-cyan-200 border border-cyan-400/40":"text-slate-400 hover:text-slate-200"}`,children:r&&F==="iso"?"Iso":Xn[F].label},F))}),M.jsxs("button",{type:"button",onClick:()=>g(F=>!F),title:"Toggle live Depth Anything V2 3D holographic relief mesh",className:`px-2 py-1 rounded-lg border text-[10px] font-medium flex items-center gap-1 backdrop-blur-md transition-all ${p?"bg-violet-500/25 border-violet-400/50 text-violet-200":"bg-obsidian-950/80 border-slate-700/60 text-slate-400 hover:text-slate-200"}`,children:[M.jsx(Ux,{className:"w-3 h-3"}),M.jsx("span",{children:r?"Mesh":"Depth Mesh"})]}),M.jsx("button",{type:"button",onClick:()=>_(F=>!F),title:"Toggle 3D floating labels",className:`p-1 rounded-lg border backdrop-blur-md transition-all ${x?"bg-cyan-500/20 border-cyan-400/40 text-cyan-200":"bg-obsidian-950/80 border-slate-700/60 text-slate-400"}`,children:M.jsx(mx,{className:"w-3.5 h-3.5"})})]})]}),M.jsxs("div",{className:"absolute bottom-2 left-2 right-2 flex items-center justify-between gap-2 pointer-events-none",children:[M.jsxs("div",{className:"flex items-center gap-1.5 text-[10px] font-mono text-slate-400/85 bg-obsidian-950/75 px-2 py-0.5 rounded border border-slate-800/70 truncate",children:[M.jsx(fx,{className:"w-3 h-3 text-cyan-400 shrink-0"}),M.jsx("span",{className:"truncate",children:"Drag orbit · Scroll zoom · Click badge to lock"})]}),r&&((R=s==null?void 0:s.lanes)==null?void 0:R.ok)&&M.jsxs("div",{className:"px-2 py-0.5 rounded bg-obsidian-950/80 border border-emerald-500/30 text-[9px] font-mono text-emerald-300 shrink-0",children:["OFF ",s.lanes.lateral_offset_m>=0?"+":"",s.lanes.lateral_offset_m.toFixed(2),"m"]})]})]})};function Ed({values:s,color:e="#22d3ee",height:t=36}){if(!s||s.length<2)return M.jsx("div",{style:{height:t},className:"w-full rounded bg-obsidian-950/60 border border-slate-800/70 flex items-center justify-center text-[9px] font-mono text-slate-600",children:"Awaiting samples…"});const r=Math.min(...s),l=Math.max(...s)-r||1,u=s.map((d,h)=>{const p=h/(s.length-1)*100,g=92-(d-r)/l*84;return`${p.toFixed(1)},${g.toFixed(1)}`}).join(" ");return M.jsx("svg",{viewBox:"0 0 100 100",preserveAspectRatio:"none",style:{height:t},className:"w-full rounded bg-obsidian-950/70 border border-slate-800/80",children:M.jsx("polyline",{fill:"none",stroke:e,strokeWidth:"2.4",points:u})})}function Vi({label:s,checked:e,onChange:t,accent:r="cyan"}){const a=r==="violet"?"bg-violet-500":r==="amber"?"bg-amber-500":"bg-cyan-500";return M.jsxs("label",{className:"flex items-center justify-between py-1 cursor-pointer group",children:[M.jsx("span",{className:"text-[11px] text-slate-300 group-hover:text-slate-100",children:s}),M.jsx("button",{type:"button",onClick:()=>t(!e),className:`w-8 h-4.5 rounded-full p-0.5 transition-colors ${e?a:"bg-slate-700"}`,children:M.jsx("div",{className:`w-3.5 h-3.5 rounded-full bg-white shadow transition-transform ${e?"translate-x-3.5":"translate-x-0"}`})})]})}function qo({label:s,value:e,min:t,max:r,step:a,suffix:l="",onChange:u}){return M.jsxs("div",{className:"py-1",children:[M.jsxs("div",{className:"flex items-center justify-between text-[10px] mb-1",children:[M.jsx("span",{className:"text-slate-300",children:s}),M.jsxs("span",{className:"font-mono text-cyan-300 tabular-nums",children:[a<1?e.toFixed(2):e,l]})]}),M.jsx("input",{type:"range",min:t,max:r,step:a,value:e,onChange:d=>u(Number(d.target.value)),className:"w-full adas-slider"})]})}const Ow=({telemetry:s,selectedEntityId:e,onSelectEntity:t,onUpdateConfig:r,onResetMetrics:a,onExportReport:l,onOpenOutputFolder:u,onLoadCustomModel:d})=>{var D,R,F,I,k,j,N,A,V;const[h,p]=$e.useState("entities"),g=s==null?void 0:s.situation,x=(g==null?void 0:g.alert_level)||"NOMINAL",_=(g==null?void 0:g.threat_score)??0,S=(s==null?void 0:s.entities)||[],E=s==null?void 0:s.config,w=s==null?void 0:s.counts,y=S.find(B=>B.id===e),v={CRITICAL_AEB:{box:"border-rose-500/70 bg-rose-950/40",bar:"from-rose-500 to-red-400",badge:"bg-rose-600 text-white"},WARNING:{box:"border-amber-500/60 bg-amber-950/35",bar:"from-amber-500 to-orange-400",badge:"bg-amber-500 text-obsidian-950"},ADVISORY:{box:"border-sky-500/50 bg-sky-950/30",bar:"from-sky-400 to-cyan-400",badge:"bg-sky-500/30 text-sky-200 border border-sky-400/40"},NOMINAL:{box:"border-emerald-500/35 bg-emerald-950/20",bar:"from-emerald-500 to-cyan-400",badge:"bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"}},P=v[x]||v.NOMINAL;return M.jsxs("aside",{className:"w-[332px] xl:w-[360px] shrink-0 h-full flex flex-col gap-2 overflow-hidden select-none",children:[M.jsxs("div",{className:`rounded-xl glass-panel p-3 border transition-colors ${P.box}`,children:[M.jsxs("div",{className:"flex items-center justify-between gap-2",children:[M.jsxs("div",{className:"flex items-center gap-1.5",children:[x==="CRITICAL_AEB"?M.jsx(am,{className:"w-4 h-4 text-rose-400 animate-pulse"}):x==="WARNING"?M.jsx(Nx,{className:"w-4 h-4 text-amber-400"}):M.jsx(dx,{className:"w-4 h-4 text-emerald-400"}),M.jsx("span",{className:"text-[11px] font-semibold tracking-wider uppercase text-slate-200",children:"Situation Threat"})]}),M.jsx("span",{className:`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${P.badge}`,children:x.replace("_"," ")})]}),M.jsxs("div",{className:"mt-2 flex items-end justify-between",children:[M.jsxs("div",{className:"text-2xl font-mono font-bold tabular-nums leading-none text-slate-100",children:[_.toFixed(0),M.jsx("span",{className:"text-xs text-slate-400 font-normal ml-0.5",children:"/100"})]}),M.jsx("div",{className:"text-[10px] font-mono text-right text-slate-300 max-w-[200px] truncate",children:(g==null?void 0:g.recommended_action)||"Initializing sensors…"})]}),M.jsx("div",{className:"mt-2 h-2 w-full rounded-full bg-obsidian-950/80 overflow-hidden border border-slate-800",children:M.jsx("div",{className:`h-full bg-gradient-to-r ${P.bar} transition-all duration-150`,style:{width:`${Math.max(4,Math.min(100,_))}%`}})}),M.jsx("div",{className:"mt-2 h-[44px] flex flex-col justify-center gap-1 overflow-hidden",children:g!=null&&g.reasons&&g.reasons.length>0?g.reasons.slice(0,2).map((B,Y)=>M.jsx("div",{className:"text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-950/75 border border-slate-800/90 text-slate-200 truncate",title:B,children:B},Y)):M.jsx("div",{className:"text-[10px] font-mono px-2 py-0.5 rounded bg-obsidian-950/50 border border-slate-800/60 text-slate-500",children:"No active collision hazards in ego corridor"})}),M.jsx("div",{className:"mt-2.5 grid grid-cols-4 gap-1.5 font-mono text-center",children:[{label:"PED",val:(w==null?void 0:w.pedestrians)??0,cls:"text-amber-300"},{label:"VEH",val:(w==null?void 0:w.vehicles)??0,cls:"text-emerald-300"},{label:"SIGN",val:(w==null?void 0:w.signs)??0,cls:"text-sky-300"},{label:"TL",val:(w==null?void 0:w.traffic_lights)??0,cls:"text-rose-300"}].map(B=>M.jsxs("div",{className:"rounded-lg bg-obsidian-950/75 border border-slate-800/80 py-1",children:[M.jsx("div",{className:`text-sm font-bold tabular-nums leading-tight ${B.cls}`,children:B.val}),M.jsx("div",{className:"text-[9px] text-slate-500",children:B.label})]},B.label))})]}),M.jsxs("div",{className:"flex-1 min-h-0 rounded-xl glass-panel flex flex-col overflow-hidden",children:[M.jsx("div",{className:"grid grid-cols-3 border-b border-slate-800/85 bg-obsidian-950/70 p-1 gap-1 shrink-0 relative z-20",children:[["entities","Entities",lm],["controls","Controls",Ix],["analytics","Analytics",cx]].map(([B,Y,ee])=>M.jsxs("button",{type:"button",onClick:()=>p(B),className:`py-1.5 rounded-lg text-[11px] font-medium flex items-center justify-center gap-1.5 transition-all cursor-pointer ${h===B?"bg-cyan-500/20 text-cyan-200 border border-cyan-400/40":"text-slate-400 hover:text-slate-200 border border-transparent"}`,children:[M.jsx(ee,{className:"w-3.5 h-3.5"}),M.jsx("span",{children:Y})]},B))}),M.jsxs("div",{className:"flex-1 min-h-0 overflow-y-auto p-2.5 space-y-2.5",children:[h==="entities"&&M.jsxs(M.Fragment,{children:[y&&M.jsxs("div",{className:"rounded-xl bg-cyan-950/35 border border-cyan-400/50 p-2.5 space-y-2",children:[M.jsxs("div",{className:"flex items-center justify-between",children:[M.jsxs("div",{className:"flex items-center gap-1.5",children:[M.jsx(lm,{className:"w-3.5 h-3.5 text-cyan-300"}),M.jsxs("span",{className:"text-xs font-bold text-cyan-100",children:["Kalman Lock: ",y.id," (",y.label,")"]})]}),M.jsx("button",{type:"button",onClick:B=>{B.stopPropagation(),t(null)},className:"px-1.5 py-0.5 rounded bg-slate-800/80 hover:bg-slate-700 text-[10px] font-mono text-slate-300 hover:text-white cursor-pointer",children:"UNLOCK"})]}),M.jsxs("div",{className:"grid grid-cols-2 gap-1.5 font-mono text-[10px]",children:[M.jsxs("div",{className:"p-1.5 rounded bg-obsidian-950/80 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"STATE x_k [cx, cy]"}),M.jsxs("div",{className:"text-cyan-200",children:[y.kalman_state[0].toFixed(1),","," ",y.kalman_state[1].toFixed(1)]})]}),M.jsxs("div",{className:"p-1.5 rounded bg-obsidian-950/80 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"VELOCITY [vx, vy]"}),M.jsxs("div",{className:"text-emerald-300",children:[y.kalman_state[2].toFixed(2),","," ",y.kalman_state[3].toFixed(2)," px/f"]})]}),M.jsxs("div",{className:"p-1.5 rounded bg-obsidian-950/80 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"INNOVATION y_k"}),M.jsxs("div",{className:"text-amber-300",children:[y.innovation[0].toFixed(1),","," ",y.innovation[1].toFixed(1)]})]}),M.jsxs("div",{className:"p-1.5 rounded bg-obsidian-950/80 border border-slate-800",children:[M.jsx("div",{className:"text-[9px] text-slate-500",children:"IoU · GAIN · AGE"}),M.jsxs("div",{className:"text-slate-200",children:[y.last_iou.toFixed(2)," · K=",y.kalman_gain[0].toFixed(2)," ·"," ",y.age,"f"]})]})]}),y.depth_hist.length>=2&&M.jsxs("div",{children:[M.jsxs("div",{className:"flex items-center justify-between text-[9px] font-mono text-slate-400 mb-1",children:[M.jsx("span",{children:"FEET-BAND DEPTH HISTORY"}),M.jsxs("span",{className:"text-violet-300",children:["d=",((D=y.depth_val)==null?void 0:D.toFixed(2))??"N/A"," · slope=",y.slope.toFixed(3)]})]}),M.jsx(Ed,{values:y.depth_hist,color:"#a78bfa",height:34})]})]}),S.length===0?M.jsx("div",{className:"py-10 text-center text-xs text-slate-500 font-mono",children:"No active tracks in current frame"}):M.jsx("div",{className:"space-y-1.5",children:S.map(B=>{const Y=B.id===e,ee=B.kind==="person"?Ax:B.kind==="vehicle"?lx:B.kind==="sign"?am:kx,ce=B.risk>=72?"text-rose-400":B.risk>=48?"text-amber-300":"text-emerald-300";return M.jsxs("button",{onClick:()=>t(Y?null:B.id),className:`w-full text-left p-2 rounded-lg border transition-all ${Y?"bg-cyan-500/15 border-cyan-400/60":"bg-obsidian-900/75 border-slate-800/90 hover:border-slate-600"}`,children:[M.jsxs("div",{className:"flex items-center justify-between gap-2",children:[M.jsxs("div",{className:"flex items-center gap-1.5 min-w-0",children:[M.jsx(ee,{className:`w-3.5 h-3.5 shrink-0 ${ce}`}),M.jsxs("span",{className:"text-xs font-semibold text-slate-100 truncate",children:[B.id," · ",B.label]})]}),M.jsxs("span",{className:`text-[10px] font-mono font-bold tabular-nums ${ce}`,children:[Math.round(B.risk),"%"]})]}),M.jsxs("div",{className:"mt-1 flex flex-wrap items-center gap-1 font-mono text-[9px]",children:[M.jsx("span",{className:"px-1.5 py-0.5 rounded bg-slate-800 text-cyan-300",children:B.intent}),M.jsx("span",{className:"px-1.5 py-0.5 rounded bg-slate-800 text-slate-300",children:B.side}),M.jsxs("span",{className:"px-1.5 py-0.5 rounded bg-violet-500/20 text-violet-200 border border-violet-500/30",children:["D:",B.dist_depth]}),B.kind==="person"&&M.jsxs("span",{className:`px-1.5 py-0.5 rounded border ${B.dist_grid===B.dist_depth?"bg-emerald-500/15 text-emerald-300 border-emerald-500/30":"bg-rose-500/15 text-rose-300 border-rose-500/30"}`,children:["G:",B.dist_grid]}),M.jsxs("span",{className:"ml-auto text-slate-500",children:["m=",B.missed]})]})]},B.id)})})]}),h==="controls"&&E&&M.jsxs("div",{className:"space-y-3",children:[M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5",children:[M.jsx("div",{className:"text-[10px] font-mono uppercase tracking-wider text-cyan-300 mb-1.5",children:"Perception Layers"}),M.jsx(Vi,{label:"Depth Anything V2 Field",checked:E.enable_depth,accent:"violet",onChange:B=>r({enable_depth:B})}),M.jsx(Vi,{label:"BEV Lane Polynomial Fit",checked:E.enable_lanes,onChange:B=>r({enable_lanes:B})}),M.jsx(Vi,{label:"Road Segmentation Mask & Tint",checked:E.enable_road_tint,onChange:B=>r({enable_road_tint:B})}),M.jsx(Vi,{label:"Kalman Motion Trails + Forecast",checked:E.show_trails,onChange:B=>r({show_trails:B})}),M.jsx(Vi,{label:"Feet-Band 35% Depth Strip",checked:E.show_feet_band,accent:"amber",onChange:B=>r({show_feet_band:B})}),M.jsx(Vi,{label:"Perspective Grid (FAR/MID/CLOSE)",checked:E.show_perspective_grid,onChange:B=>r({show_perspective_grid:B})}),M.jsx(Vi,{label:"BEV Sliding Windows Overlay",checked:E.lane_debug_windows,onChange:B=>r({lane_debug_windows:B})}),M.jsx(Vi,{label:"Original Transparent Classic HUD",checked:E.show_classic_hud,onChange:B=>r({show_classic_hud:B})}),M.jsx(Vi,{label:"Hybrid HSV Roadside Sign Detector",checked:E.enable_classical_sign_fallback,accent:"amber",onChange:B=>r({enable_classical_sign_fallback:B})})]}),M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-1",children:[M.jsx("div",{className:"text-[10px] font-mono uppercase tracking-wider text-cyan-300 mb-1",children:"Pipeline Tuning"}),M.jsx(qo,{label:"YOLOv8 Confidence",value:E.coco_conf,min:.15,max:.85,step:.02,onChange:B=>r({coco_conf:B})}),M.jsx(qo,{label:"Lane Overlay Alpha",value:E.lane_alpha,min:.1,max:.95,step:.05,onChange:B=>r({lane_alpha:B})}),M.jsx(qo,{label:"Road Non-Road Tint",value:E.road_tint_alpha,min:0,max:.7,step:.05,onChange:B=>r({road_tint_alpha:B})}),M.jsx(qo,{label:"Depth Input Size (px)",value:E.depth_input_size,min:168,max:448,step:28,suffix:"px",onChange:B=>r({depth_input_size:B})}),M.jsx(qo,{label:"Target FPS Cap (0=Max)",value:E.max_fps_cap,min:0,max:60,step:5,suffix:" fps",onChange:B=>r({max_fps_cap:B})}),M.jsxs("div",{className:"pt-1.5",children:[M.jsx("div",{className:"text-[10px] text-slate-300 mb-1",children:"Depth Sign Convention"}),M.jsx("div",{className:"grid grid-cols-3 gap-1",children:["auto","inverted","normal"].map(B=>M.jsx("button",{onClick:()=>r({depth_invert_mode:B}),className:`py-1 rounded text-[10px] font-mono uppercase border ${E.depth_invert_mode===B?"bg-violet-500/25 border-violet-400/60 text-violet-100":"bg-obsidian-950 border-slate-800 text-slate-400"}`,children:B},B))})]})]}),M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-2",children:[M.jsxs("div",{className:"flex items-center justify-between",children:[M.jsxs("span",{className:"text-[10px] font-mono uppercase tracking-wider text-emerald-300 flex items-center gap-1",children:[M.jsx(hf,{className:"w-3 h-3"})," Active GPU Models"]}),(s==null?void 0:s.models)&&s.models.vram_total_mb>0&&M.jsxs("span",{className:"text-[9px] font-mono text-slate-400",children:["VRAM ",s.models.vram_used_mb.toFixed(0)," /"," ",s.models.vram_total_mb.toFixed(0)," MB"]})]}),M.jsxs("div",{className:"space-y-1.5 text-[10px] font-mono",children:[M.jsxs("div",{className:"flex items-center justify-between gap-2 p-1.5 rounded bg-obsidian-950/75 border border-slate-800",children:[M.jsx("span",{className:"truncate text-slate-200",title:(R=s==null?void 0:s.models)==null?void 0:R.coco_model,children:(F=s==null?void 0:s.models)==null?void 0:F.coco_model}),M.jsxs("button",{onClick:()=>d("coco"),className:"px-1.5 py-0.5 rounded bg-slate-800 hover:bg-cyan-500/25 text-cyan-300 shrink-0 flex items-center gap-1",children:[M.jsx(Hl,{className:"w-2.5 h-2.5"})," .pt"]})]}),M.jsxs("div",{className:"flex items-center justify-between gap-2 p-1.5 rounded bg-obsidian-950/75 border border-slate-800",children:[M.jsx("span",{className:"truncate text-slate-200",title:(I=s==null?void 0:s.models)==null?void 0:I.depth_model,children:(k=s==null?void 0:s.models)==null?void 0:k.depth_model}),M.jsxs("button",{onClick:()=>d("depth"),className:"px-1.5 py-0.5 rounded bg-slate-800 hover:bg-violet-500/25 text-violet-300 shrink-0 flex items-center gap-1",children:[M.jsx(Hl,{className:"w-2.5 h-2.5"})," .pth"]})]}),M.jsxs("div",{className:"flex items-center justify-between gap-2 p-1.5 rounded bg-obsidian-950/75 border border-slate-800",children:[M.jsx("span",{className:"truncate text-slate-200",title:(j=s==null?void 0:s.models)==null?void 0:j.sign_model,children:(N=s==null?void 0:s.models)==null?void 0:N.sign_model}),M.jsxs("button",{onClick:()=>d("sign"),className:"px-1.5 py-0.5 rounded bg-slate-800 hover:bg-amber-500/25 text-amber-300 shrink-0 flex items-center gap-1",children:[M.jsx(Hl,{className:"w-2.5 h-2.5"})," .pt"]})]})]})]}),M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-1.5",children:[M.jsxs("div",{className:"text-[10px] font-mono uppercase tracking-wider text-cyan-300 flex items-center gap-1",children:[M.jsx(_x,{className:"w-3 h-3"})," Export Suite"]}),M.jsxs("div",{className:"grid grid-cols-2 gap-1.5",children:[M.jsxs("button",{onClick:l,className:"py-1.5 px-2 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-[11px] font-medium text-cyan-100 flex items-center justify-center gap-1.5",children:[M.jsx(px,{className:"w-3.5 h-3.5"}),"CSV + JSON"]}),M.jsxs("button",{onClick:u,className:"py-1.5 px-2 rounded-lg bg-obsidian-950 hover:bg-obsidian-800 border border-slate-700 text-[11px] font-medium text-slate-200 flex items-center justify-center gap-1.5",children:[M.jsx(b0,{className:"w-3.5 h-3.5 text-amber-300"}),"Open output/"]})]})]})]}),h==="analytics"&&M.jsxs("div",{className:"space-y-3",children:[M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5",children:[M.jsxs("div",{className:"flex items-center justify-between mb-2",children:[M.jsx("span",{className:"text-[10px] font-mono uppercase tracking-wider text-cyan-300",children:"Grid vs. Depth Validation"}),M.jsxs("button",{onClick:a,className:"text-[9px] font-mono text-slate-400 hover:text-cyan-300 flex items-center gap-1",children:[M.jsx(C0,{className:"w-2.5 h-2.5"})," Reset"]})]}),(s==null?void 0:s.mismatch)&&M.jsxs(M.Fragment,{children:[M.jsxs("div",{className:"grid grid-cols-4 gap-1 text-[9px] font-mono text-center mb-2",children:[M.jsx("div",{className:"text-slate-500 flex items-center justify-center",children:"G \\ D"}),M.jsx("div",{className:"text-rose-300 font-semibold",children:"CLOSE"}),M.jsx("div",{className:"text-amber-300 font-semibold",children:"MID"}),M.jsx("div",{className:"text-cyan-300 font-semibold",children:"FAR"}),["CLOSE","MID","FAR"].map(B=>M.jsxs(M0.Fragment,{children:[M.jsx("div",{className:"text-slate-400 font-semibold flex items-center justify-center",children:B}),["CLOSE","MID","FAR"].map(Y=>{var W,J,O;const ee=((O=(J=(W=s.mismatch)==null?void 0:W.confusion)==null?void 0:J[B])==null?void 0:O[Y])??0,ce=B===Y;return M.jsx("div",{className:`py-1.5 rounded border tabular-nums ${ce?"bg-emerald-500/20 border-emerald-500/40 text-emerald-200 font-bold":ee>0?"bg-rose-500/15 border-rose-500/35 text-rose-200":"bg-obsidian-950/70 border-slate-800 text-slate-500"}`,children:ee},Y)})]},B))]}),M.jsxs("div",{className:"flex items-center justify-between text-[10px] font-mono text-slate-400 border-t border-slate-800 pt-1.5",children:[M.jsxs("span",{children:["Compared: ",s.mismatch.total_compared]}),M.jsxs("span",{children:["False C/M/F: ",s.mismatch.false_close,"/",s.mismatch.false_mid,"/",s.mismatch.false_far]})]})]})]}),(s==null?void 0:s.latency_ms)&&M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-1.5",children:[M.jsxs("div",{className:"flex items-center justify-between",children:[M.jsxs("span",{className:"text-[10px] font-mono uppercase tracking-wider text-cyan-300 flex items-center gap-1",children:[M.jsx(vx,{className:"w-3 h-3"})," GPU Pipeline Latency"]}),M.jsxs("span",{className:"text-[10px] font-mono text-emerald-300 font-bold",children:[s.latency_ms.total.toFixed(1)," ms"]})]}),[["Road Seg (HSV)",s.latency_ms.road,"bg-sky-400"],["Depth Anything V2",s.latency_ms.depth,"bg-violet-400"],["YOLOv8 CUDA",s.latency_ms.yolo,"bg-emerald-400"],["BEV + Hough + Fit",s.latency_ms.lane,"bg-cyan-400"],["Kalman + Reason",s.latency_ms.tracking,"bg-amber-400"],["HUD Render",s.latency_ms.render,"bg-pink-400"]].map(([B,Y,ee])=>{const ce=Math.min(100,Y/Math.max(1,s.latency_ms.total)*100);return M.jsxs("div",{className:"space-y-0.5",children:[M.jsxs("div",{className:"flex justify-between text-[10px] font-mono",children:[M.jsx("span",{className:"text-slate-300",children:B}),M.jsxs("span",{className:"text-slate-400 tabular-nums",children:[Y.toFixed(1)," ms"]})]}),M.jsx("div",{className:"h-1.5 rounded-full bg-obsidian-950 overflow-hidden",children:M.jsx("div",{className:`h-full ${ee}`,style:{width:`${ce}%`}})})]},B)})]}),M.jsxs("div",{className:"rounded-lg bg-obsidian-900/75 border border-slate-800 p-2.5 space-y-2",children:[M.jsxs("div",{children:[M.jsxs("div",{className:"flex justify-between text-[10px] font-mono text-slate-400 mb-1",children:[M.jsxs("span",{className:"flex items-center gap-1",children:[M.jsx(w0,{className:"w-3 h-3 text-rose-400"})," Threat Score Timeline"]}),M.jsxs("span",{className:"text-rose-300",children:[_.toFixed(0),"%"]})]}),M.jsx(Ed,{values:((A=s==null?void 0:s.charts)==null?void 0:A.threat)||[],color:"#f43f5e",height:42})]}),M.jsxs("div",{children:[M.jsxs("div",{className:"flex justify-between text-[10px] font-mono text-slate-400 mb-1",children:[M.jsx("span",{children:"Pipeline Throughput (FPS)"}),M.jsxs("span",{className:"text-cyan-300",children:[((s==null?void 0:s.fps)??0).toFixed(1)," FPS"]})]}),M.jsx(Ed,{values:((V=s==null?void 0:s.charts)==null?void 0:V.fps)||[],color:"#22d3ee",height:38})]})]})]})]})]})]})},zw=({telemetry:s,scenarios:e,layout:t,audioEnabled:r,onChangeLayout:a,onSelectScenario:l,onPickLocalVideo:u,onOpenWebcam:d,onToggleAudio:h,onToggleRecording:p,onTakeSnapshot:g,onOpenMathModal:x})=>{var v;const[_,S]=$e.useState(!1),E=!!(s!=null&&s.recording),w=(s==null?void 0:s.fps)??0,y=((v=s==null?void 0:s.models)==null?void 0:v.gpu_name)||(s==null?void 0:s.gpu_name)||"GPU";return M.jsxs("header",{className:"h-12 shrink-0 px-3 bg-obsidian-950/95 border-b border-slate-800/85 flex items-center justify-between gap-2 z-40 select-none",children:[M.jsxs("div",{className:"flex items-center gap-2.5 min-w-0",children:[M.jsxs("div",{className:"flex items-center gap-2 pr-2.5 border-r border-slate-800",children:[M.jsx("div",{className:"relative w-7 h-7 rounded-lg bg-gradient-to-br from-cyan-400 via-sky-500 to-indigo-600 flex items-center justify-center shadow-glowCyan",children:M.jsx(A0,{className:"w-4 h-4 text-obsidian-950 stroke-[2.5]"})}),M.jsxs("div",{className:"leading-none",children:[M.jsx("div",{className:"text-xs font-bold tracking-[0.16em] text-slate-100",children:"AETHER ADAS"}),M.jsx("div",{className:"text-[9px] font-mono tracking-wider text-cyan-400/90",children:"PERCEPTION STUDIO"})]})]}),M.jsxs("div",{className:"relative",children:[M.jsxs("button",{onClick:()=>S(P=>!P),className:"h-8 px-2.5 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 border border-slate-700/70 hover:border-cyan-500/50 flex items-center gap-2 text-xs text-slate-200 transition-all",children:[M.jsx(gx,{className:"w-3.5 h-3.5 text-cyan-400 shrink-0"}),M.jsx("span",{className:"max-w-[175px] truncate font-medium",children:(s==null?void 0:s.source_name)||"Select Scenario"}),M.jsx(ux,{className:"w-3.5 h-3.5 text-slate-400"})]}),_&&M.jsxs(M.Fragment,{children:[M.jsx("div",{className:"fixed inset-0 z-40",onClick:()=>S(!1)}),M.jsxs("div",{className:"absolute left-0 mt-2 w-[380px] rounded-xl glass-panel border border-cyan-500/30 p-2 z-50 shadow-2xl",children:[M.jsxs("div",{className:"flex items-center justify-between px-2 py-1.5 mb-1 border-b border-slate-800",children:[M.jsxs("span",{className:"text-[10px] font-mono uppercase tracking-wider text-cyan-300",children:["Driving Scenarios (",e.length,")"]}),M.jsxs("div",{className:"flex items-center gap-1",children:[M.jsxs("button",{onClick:()=>{S(!1),u()},className:"px-2 py-1 rounded bg-cyan-500/20 hover:bg-cyan-500/30 border border-cyan-400/40 text-[10px] text-cyan-100 flex items-center gap-1",children:[M.jsx(b0,{className:"w-3 h-3"}),"Open File"]}),M.jsxs("button",{onClick:()=>{S(!1),d()},className:"px-2 py-1 rounded bg-emerald-500/20 hover:bg-emerald-500/30 border border-emerald-400/40 text-[10px] text-emerald-100 flex items-center gap-1",children:[M.jsx(Gx,{className:"w-3 h-3"}),"Webcam"]})]})]}),M.jsx("div",{className:"max-h-[380px] overflow-y-auto space-y-1.5 pr-0.5",children:e.map(P=>M.jsxs("button",{onClick:()=>{S(!1),l(P.path)},className:`w-full text-left p-1.5 rounded-lg border flex items-center gap-2.5 transition-all ${P.filename===(s==null?void 0:s.source_name)?"bg-cyan-500/15 border-cyan-400/60":"bg-obsidian-900/70 border-slate-800 hover:border-slate-600"}`,children:[M.jsx("img",{src:`/api/scenarios/${encodeURIComponent(P.filename)}/thumb`,alt:P.title,className:"w-24 h-14 object-cover rounded border border-slate-700/80 shrink-0 bg-obsidian-950"}),M.jsxs("div",{className:"min-w-0 flex-1",children:[M.jsxs("div",{className:"flex items-center justify-between gap-1",children:[M.jsx("span",{className:"text-xs font-semibold text-slate-100 truncate",children:P.title}),M.jsx("span",{className:"px-1.5 py-0.5 rounded bg-slate-800 text-[9px] font-mono text-cyan-300 shrink-0",children:P.tag})]}),M.jsx("p",{className:"text-[10px] text-slate-400 line-clamp-2 mt-0.5 leading-snug",children:P.desc}),M.jsxs("div",{className:"text-[9px] font-mono text-slate-500 mt-1",children:[P.width,"×",P.height," · ",P.fps,"fps · ",P.duration_s,"s (",P.frames,"f)"]})]})]},P.path))})]})]})]})]}),M.jsx("div",{className:"flex items-center bg-obsidian-900 border border-slate-800 rounded-lg p-0.5",children:[["matrix","Command Matrix",yx],["world3d","3D FSD World",T0],["wipe","Wipe Compare",Fx],["lab","Lab X-Ray",wx]].map(([P,D,R])=>M.jsxs("button",{onClick:()=>a(P),className:`px-2.5 py-1 rounded-md text-[11px] font-medium flex items-center gap-1.5 transition-all ${t===P?"bg-cyan-500/20 text-cyan-200 border border-cyan-400/40 shadow-glowCyan":"text-slate-400 hover:text-slate-200 border border-transparent"}`,children:[M.jsx(R,{className:"w-3.5 h-3.5"}),M.jsx("span",{className:"hidden xl:inline",children:D})]},P))}),M.jsxs("div",{className:"flex items-center gap-1.5",children:[M.jsxs("button",{onClick:x,title:"Live Mathematical & Algorithmic Equations (Explanation.pdf)",className:"h-8 px-2.5 rounded-lg bg-indigo-500/15 hover:bg-indigo-500/25 border border-indigo-400/40 text-indigo-200 text-[11px] font-medium flex items-center gap-1.5 transition-all",children:[M.jsx(R0,{className:"w-3.5 h-3.5"}),M.jsx("span",{className:"hidden lg:inline",children:"Math X-Ray"})]}),M.jsx("button",{onClick:h,title:r?"Mute cockpit radar chimes":"Enable cockpit radar chimes",className:`h-8 w-8 rounded-lg border flex items-center justify-center transition-all ${r?"bg-amber-500/20 border-amber-400/50 text-amber-200":"bg-obsidian-850 border-slate-700/70 text-slate-400 hover:text-slate-200"}`,children:r?M.jsx(Bx,{className:"w-3.5 h-3.5"}):M.jsx(Hx,{className:"w-3.5 h-3.5"})}),M.jsx("button",{onClick:g,title:"Save Annotated + Depth + BEV PNG snapshots to output/",className:"h-8 w-8 rounded-lg bg-obsidian-850 hover:bg-obsidian-800 border border-slate-700/70 text-slate-300 hover:text-cyan-300 flex items-center justify-center transition-all",children:M.jsx(ax,{className:"w-3.5 h-3.5"})}),M.jsxs("button",{onClick:p,title:"Record Windows-safe AVI + MP4 (Annotated, RGB|Depth, BEV)",className:`h-8 px-2.5 rounded-lg border text-[11px] font-mono font-semibold flex items-center gap-1.5 transition-all ${E?"bg-rose-600/90 border-rose-300 text-white shadow-glowRed":"bg-obsidian-850 hover:bg-obsidian-800 border-slate-700/70 text-slate-200"}`,children:[M.jsx("span",{className:`w-2 h-2 rounded-full ${E?"bg-white animate-ping":"bg-rose-500"}`}),M.jsx("span",{children:E?`REC ${(s==null?void 0:s.recorded_frames)??0}f`:"REC"})]}),M.jsxs("div",{className:"hidden md:flex items-center gap-2 h-8 px-2.5 rounded-lg bg-obsidian-900 border border-slate-800 font-mono text-[10px]",children:[M.jsx(hf,{className:"w-3.5 h-3.5 text-emerald-400 shrink-0"}),M.jsx("span",{className:"text-slate-300 max-w-[125px] truncate",title:y,children:y.replace("NVIDIA GeForce ","").replace(" Laptop GPU","")}),M.jsxs("span",{className:"text-cyan-300 font-semibold tabular-nums",children:[w.toFixed(1)," FPS"]})]})]})]})},Bl={default:{label:"Default",pts:[[.43,.62],[.57,.62],[.93,.98],[.07,.98]]},urban_dashcam:{label:"Urban",pts:[[.4,.58],[.6,.58],[.92,.94],[.08,.94]]},wide_hood:{label:"Wide Hood",pts:[[.38,.6],[.62,.6],[.9,.86],[.1,.86]]},highway_narrow:{label:"Highway",pts:[[.45,.63],[.55,.63],[.86,.96],[.14,.96]]}},Bw=["TL","TR","BR","BL"],_0=({telemetry:s,wipeMode:e=!1,selectedEntityId:t,onSelectEntity:r,onUpdateConfig:a,onDropVideo:l})=>{var V,B;const u=$e.useRef(null),[d,h]=$e.useState(!1),[p,g]=$e.useState(null),[x,_]=$e.useState(Bl.default.pts),[S,E]=$e.useState(50),[w,y]=$e.useState("ann_depth"),[v,P]=$e.useState(!1),[D,R]=$e.useState(!1);$e.useEffect(()=>{var Y,ee;p===null&&((ee=(Y=s==null?void 0:s.config)==null?void 0:Y.bev_src_points)==null?void 0:ee.length)===4&&_(s.config.bev_src_points)},[(V=s==null?void 0:s.config)==null?void 0:V.bev_src_points,p]);const F=Y=>{const ee=u.current;if(!ee)return;const ce=ee.getBoundingClientRect(),W=Math.max(.02,Math.min(.98,(Y.clientX-ce.left)/ce.width)),J=Math.max(.05,Math.min(.99,(Y.clientY-ce.top)/ce.height));if(v&&e){E(Math.round(W*1e3)/10);return}p!==null&&d&&_(O=>O.map((se,z)=>z===p?[Number(W.toFixed(3)),Number(J.toFixed(3))]:se))},I=()=>{p!==null&&(a({bev_src_points:x}),g(null)),v&&P(!1)},k=Y=>{if(d||e)return;const ee=u.current,ce=s==null?void 0:s.entities,W=s==null?void 0:s.proc_size;if(!ee||!ce||!W)return;const J=ee.getBoundingClientRect(),O=(Y.clientX-J.left)/J.width*W[0],ae=(Y.clientY-J.top)/J.height*W[1],se=ce.find(z=>{const[oe,Ne,ne,fe]=z.bbox;return O>=oe&&O<=ne&&ae>=Ne&&ae<=fe});r(se?se.id===t?null:se.id:null)},j=w==="raw_depth"?"raw":"annotated",N=w==="ann_raw"?"raw":"depth",A=((B=s==null?void 0:s.situation)==null?void 0:B.alert_level)||"NOMINAL";return M.jsxs("div",{className:`relative w-full h-full rounded-xl overflow-hidden glass-panel flex flex-col select-none ${A==="CRITICAL_AEB"?"aeb-critical border-rose-500/70":""}`,onDragOver:Y=>{Y.preventDefault(),R(!0)},onDragLeave:()=>R(!1),onDrop:Y=>{var ce;Y.preventDefault(),R(!1);const ee=(ce=Y.dataTransfer.files)==null?void 0:ce[0];ee&&l(ee)},children:[M.jsxs("div",{ref:u,onClick:k,onPointerMove:F,onPointerUp:I,onPointerLeave:I,className:"relative flex-1 w-full h-full bg-obsidian-950 overflow-hidden flex items-center justify-center",children:[e?M.jsxs("div",{className:"relative w-full h-full",children:[M.jsx("div",{className:"absolute inset-0",children:M.jsx(qs,{stream:N,className:"w-full h-full",fit:"fill"})}),M.jsx("div",{className:"absolute inset-0 overflow-hidden",style:{clipPath:`inset(0 ${100-S}% 0 0)`},children:M.jsx(qs,{stream:j,className:"w-full h-full",fit:"fill"})}),M.jsx("div",{onPointerDown:Y=>{Y.stopPropagation(),P(!0)},style:{left:`${S}%`},className:"absolute top-0 bottom-0 w-0.5 bg-cyan-300 shadow-[0_0_16px_#22d3ee] cursor-ew-resize z-20",children:M.jsx("div",{className:"absolute top-1/2 -translate-x-1/2 -translate-y-1/2 w-8 h-8 rounded-full bg-obsidian-950/90 border-2 border-cyan-400 flex items-center justify-center shadow-glowCyan",children:M.jsx(Tx,{className:"w-4 h-4 text-cyan-300"})})}),M.jsx("div",{className:"absolute bottom-3 left-3 px-2.5 py-1 rounded bg-obsidian-950/80 border border-cyan-500/40 text-[10px] font-mono text-cyan-200",children:w==="raw_depth"?"RAW RGB CAMERA":"ADAS PERCEPTION HUD"}),M.jsx("div",{className:"absolute bottom-3 right-3 px-2.5 py-1 rounded bg-obsidian-950/80 border border-violet-500/40 text-[10px] font-mono text-violet-200",children:w==="ann_raw"?"RAW RGB CAMERA":"DEPTH ANYTHING V2 FIELD"})]}):M.jsx(qs,{stream:"annotated",className:"w-full h-full",fit:"fill"}),d&&!e&&M.jsxs("svg",{viewBox:"0 0 100 100",preserveAspectRatio:"none",className:"absolute inset-0 w-full h-full z-20",children:[M.jsx("polygon",{points:x.map(([Y,ee])=>`${Y*100},${ee*100}`).join(" "),fill:"rgba(34, 211, 238, 0.16)",stroke:"#22d3ee",strokeWidth:"0.45",strokeDasharray:"1.5,1"}),x.map(([Y,ee],ce)=>M.jsxs("g",{className:"cursor-move",onPointerDown:W=>{W.stopPropagation(),g(ce)},children:[M.jsx("circle",{cx:Y*100,cy:ee*100,r:"2.4",fill:"rgba(8, 12, 22, 0.85)",stroke:"#22d3ee",strokeWidth:"0.6"}),M.jsx("circle",{cx:Y*100,cy:ee*100,r:"0.8",fill:"#67e8f9"})]},ce))]}),d&&!e&&M.jsx("div",{className:"pointer-events-none absolute inset-0 z-20",children:x.map(([Y,ee],ce)=>M.jsxs("div",{style:{left:`${Y*100}%`,top:`${ee*100}%`},className:"absolute -translate-x-1/2 -translate-y-7 px-1.5 py-0.5 rounded bg-obsidian-950/90 border border-cyan-400/60 text-[9px] font-mono text-cyan-200",children:[Bw[ce]," (",Y.toFixed(2),",",ee.toFixed(2),")"]},ce))}),D&&M.jsxs("div",{className:"absolute inset-0 z-30 bg-cyan-950/80 backdrop-blur-sm border-2 border-dashed border-cyan-400 flex flex-col items-center justify-center gap-2",children:[M.jsx(Hl,{className:"w-10 h-10 text-cyan-300 animate-bounce"}),M.jsx("div",{className:"text-sm font-semibold text-cyan-100",children:"Drop Driving Video to Analyze Live"}),M.jsx("div",{className:"text-xs text-cyan-300/80 font-mono",children:"MP4 · AVI · MOV · MKV"})]})]}),M.jsxs("div",{className:"absolute top-2.5 left-2.5 flex items-center gap-2 pointer-events-none z-10",children:[M.jsxs("div",{className:"px-2.5 py-1 rounded-lg bg-obsidian-950/80 border border-slate-700/70 backdrop-blur-md flex items-center gap-1.5",children:[M.jsx(zx,{className:"w-3.5 h-3.5 text-cyan-400"}),M.jsx("span",{className:"text-[11px] font-semibold tracking-wider uppercase text-slate-100",children:e?"Split Wipe Comparator":"Perception HUD"}),(s==null?void 0:s.source_name)&&M.jsxs("span",{className:"text-[10px] font-mono text-slate-400 max-w-[160px] truncate",children:["· ",s.source_name]})]}),A==="CRITICAL_AEB"&&M.jsx("div",{className:"px-2.5 py-1 rounded-lg bg-rose-600/90 border border-rose-300 text-[11px] font-bold tracking-wider text-white animate-pulse",children:"⚠ AEB COLLISION ALERT"})]}),M.jsx("div",{className:"absolute top-2.5 right-2.5 flex items-center gap-1.5 z-20",children:e?M.jsx("div",{className:"flex items-center bg-obsidian-950/85 border border-slate-700/70 rounded-lg p-0.5 backdrop-blur-md",children:[["ann_depth","HUD ↔ Depth"],["raw_depth","RGB ↔ Depth"],["ann_raw","HUD ↔ RGB"]].map(([Y,ee])=>M.jsx("button",{onClick:()=>y(Y),className:`px-2 py-0.5 rounded text-[10px] font-medium transition-all ${w===Y?"bg-cyan-500/25 text-cyan-200 border border-cyan-400/40":"text-slate-400 hover:text-slate-200"}`,children:ee},Y))}):M.jsxs(M.Fragment,{children:[M.jsxs("button",{onClick:()=>h(Y=>!Y),className:`px-2.5 py-1 rounded-lg border text-[10px] font-semibold flex items-center gap-1.5 backdrop-blur-md transition-all ${d?"bg-cyan-500/30 border-cyan-300 text-cyan-100 shadow-glowCyan":"bg-obsidian-950/80 border-slate-700/60 text-slate-300 hover:border-cyan-400/50"}`,children:[M.jsx(hx,{className:"w-3.5 h-3.5"}),M.jsx("span",{children:d?"Done BEV Calib":"BEV Calib"})]}),d&&M.jsxs("div",{className:"flex items-center gap-1 bg-obsidian-950/90 border border-cyan-500/40 rounded-lg p-0.5 backdrop-blur-md",children:[Object.entries(Bl).map(([Y,ee])=>M.jsx("button",{onClick:()=>{_(ee.pts),a({bev_src_points:ee.pts})},className:"px-1.5 py-0.5 rounded text-[10px] text-slate-300 hover:bg-cyan-500/20 hover:text-cyan-200",children:ee.label},Y)),M.jsx("button",{onClick:()=>{_(Bl.default.pts),a({bev_src_points:Bl.default.pts})},title:"Reset Homography",className:"p-1 text-slate-400 hover:text-cyan-300",children:M.jsx(C0,{className:"w-3 h-3"})})]})]})}),!e&&!d&&M.jsx("div",{className:"absolute bottom-2 left-2.5 px-2 py-0.5 rounded bg-obsidian-950/70 border border-slate-800/70 text-[10px] font-mono text-slate-400 pointer-events-none",children:"Click any tracked box to inspect Kalman state · Drop video to load"})]})};class Hw{constructor(){xr(this,"ctx",null);xr(this,"lastAlertTime",0)}ensureContext(){try{if(!this.ctx){const e=window.AudioContext||window.webkitAudioContext;this.ctx=new e}return this.ctx.state==="suspended"&&this.ctx.resume(),this.ctx}catch{return null}}playAlert(e){const t=performance.now(),r=e==="CRITICAL_AEB"?900:2200;if(t-this.lastAlertTime<r)return;this.lastAlertTime=t;const a=this.ensureContext();if(!a)return;const l=a.currentTime;if(e==="CRITICAL_AEB")[0,.14,.28].forEach(u=>{const d=a.createOscillator(),h=a.createGain();d.type="triangle",d.frequency.setValueAtTime(1180,l+u),d.frequency.exponentialRampToValueAtTime(880,l+u+.09),h.gain.setValueAtTime(.001,l+u),h.gain.exponentialRampToValueAtTime(.11,l+u+.015),h.gain.exponentialRampToValueAtTime(.001,l+u+.11),d.connect(h),h.connect(a.destination),d.start(l+u),d.stop(l+u+.12)});else{const u=a.createOscillator(),d=a.createGain();u.type="sine",u.frequency.setValueAtTime(740,l),d.gain.setValueAtTime(.001,l),d.gain.exponentialRampToValueAtTime(.06,l+.02),d.gain.exponentialRampToValueAtTime(.001,l+.18),u.connect(d),d.connect(a.destination),u.start(l),u.stop(l+.2)}}playClick(){const e=this.ensureContext();if(!e)return;const t=e.currentTime,r=e.createOscillator(),a=e.createGain();r.type="sine",r.frequency.setValueAtTime(520,t),a.gain.setValueAtTime(.03,t),a.gain.exponentialRampToValueAtTime(.001,t+.05),r.connect(a),a.connect(e.destination),r.start(t),r.stop(t+.06)}}const y0=new Hw;function Vw(){const[s,e]=$e.useState(null),[t,r]=$e.useState([]),[a,l]=$e.useState("matrix"),[u,d]=$e.useState(null),[h,p]=$e.useState(!1),[g,x]=$e.useState(!1),[_,S]=$e.useState(null),E=$e.useRef(null),w=$e.useRef(h);w.current=h;const y=$e.useCallback(W=>{S(W),window.setTimeout(()=>{S(J=>J===W?null:J)},3600)},[]),v=$e.useCallback(async()=>{try{const W=await fetch("/api/scenarios");if(W.ok){const J=await W.json();r(J.scenarios||[])}}catch{}},[]);$e.useEffect(()=>{let W=null,J=!1,O=null;const ae=()=>{if(J)return;const z=`${window.location.protocol==="https:"?"wss:":"ws:"}//${window.location.host}/ws/telemetry`;W=new WebSocket(z),W.onopen=()=>{v()},W.onmessage=oe=>{var Ne;try{const ne=JSON.parse(oe.data);if(e(ne),w.current&&ne.ready&&ne.playing){const fe=(Ne=ne.situation)==null?void 0:Ne.alert_level;(fe==="CRITICAL_AEB"||fe==="WARNING")&&y0.playAlert(fe)}}catch{}},W.onclose=()=>{J||(O=window.setTimeout(ae,900))},W.onerror=()=>{W==null||W.close()}};return ae(),()=>{J=!0,O&&window.clearTimeout(O),W==null||W.close()}},[v]);const P=$e.useCallback(async(W,J)=>(await fetch(W,{method:"POST",headers:J!==void 0?{"Content-Type":"application/json"}:void 0,body:J!==void 0?JSON.stringify(J):void 0})).json(),[]),D=$e.useCallback(async W=>{try{await fetch("/api/config",{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify(W)})}catch{}},[]),R=$e.useCallback(async(W,J)=>{await P("/api/playback",{action:W,...J})},[P]),F=$e.useCallback(async W=>{d(W);try{await P("/api/entity/select",{entity_id:W})}catch{}},[P]),I=$e.useCallback(async W=>{const J=await P("/api/source/video",{path:W});J.ok&&(d(null),y(`Loaded scenario: ${J.name}`),v())},[P,v,y]),k=$e.useCallback(async W=>{const J=new FormData;J.append("file",W),y(`Loading ${W.name}…`);const O=await fetch("/api/source/upload",{method:"POST",body:J});if(O.ok){const ae=await O.json();d(null),y(`Active source: ${ae.name}`),v()}},[v,y]),j=$e.useCallback(async()=>{var W,J,O;if((J=(W=window.pywebview)==null?void 0:W.api)!=null&&J.pick_video_file){const ae=await window.pywebview.api.pick_video_file();ae&&await I(ae);return}(O=E.current)==null||O.click()},[I]),N=$e.useCallback(async()=>{(await P("/api/source/webcam",{camera_index:0})).ok?y("Switched to Live Camera #0"):y("No webcam detected on index 0")},[P,y]),A=$e.useCallback(async()=>{var W;if(s!=null&&s.recording){const O=((W=(await P("/api/recording/stop")).summary)==null?void 0:W.frames_written)??0;y(`Saved AVI + MP4 streams (${O} frames) to output/`)}else await P("/api/recording/start"),y("Recording Annotated, RGB|Depth & BEV (AVI + MP4)…")},[P,y,s==null?void 0:s.recording]),V=$e.useCallback(async()=>{(await P("/api/snapshot")).ok&&y("Saved Annotated + Depth + BEV PNG snapshots to output/")},[P,y]),B=$e.useCallback(async()=>{const W=await P("/api/export/report");W.ok&&y(`Exported telemetry CSV & JSON (${W.frames_logged} frames) to output/`)},[P,y]),Y=$e.useCallback(async()=>{var W,J;if((J=(W=window.pywebview)==null?void 0:W.api)!=null&&J.open_output_folder){await window.pywebview.api.open_output_folder();return}await P("/api/output/open")},[P]),ee=$e.useCallback(async W=>{var J,O;if((O=(J=window.pywebview)==null?void 0:J.api)!=null&&O.pick_model_file){const ae=await window.pywebview.api.pick_model_file(W);if(!ae)return;y(`Loading ${W.toUpperCase()} weights…`);const se=await P("/api/models/load",{kind:W,path:ae});se.ok?y(`Loaded custom ${W.toUpperCase()} weights!`):y(`Model load failed: ${se.detail||se.error||"error"}`)}else{const ae=window.prompt(`Enter full local path to custom ${W.toUpperCase()} weight file:`);if(!ae)return;(await P("/api/models/load",{kind:W,path:ae})).ok&&y(`Loaded custom ${W.toUpperCase()} weights!`)}},[P,y]);$e.useEffect(()=>{const W=J=>{J.target instanceof HTMLInputElement||J.target instanceof HTMLTextAreaElement||(J.code==="Space"?(J.preventDefault(),R("toggle")):J.key==="ArrowRight"?R("step",{delta:1}):J.key==="ArrowLeft"?R("step",{delta:-3}):J.key==="1"?l("matrix"):J.key==="2"?l("world3d"):J.key==="3"?l("wipe"):J.key==="4"?l("lab"):J.key.toLowerCase()==="m"?x(O=>!O):J.key.toLowerCase()==="r"&&A())};return window.addEventListener("keydown",W),()=>window.removeEventListener("keydown",W)},[R,A]);const ce=!!(s!=null&&s.ready);return M.jsxs("div",{className:"h-screen w-screen flex flex-col bg-obsidian-950 hud-grid-bg text-slate-100 overflow-hidden",children:[M.jsx("input",{ref:E,type:"file",accept:"video/*",className:"hidden",onChange:W=>{var O;const J=(O=W.target.files)==null?void 0:O[0];J&&k(J),W.target.value=""}}),M.jsx(zw,{telemetry:s,scenarios:t,layout:a,audioEnabled:h,onChangeLayout:l,onSelectScenario:I,onPickLocalVideo:j,onOpenWebcam:N,onToggleAudio:()=>{const W=!h;p(W),W&&y0.playClick(),y(W?"Cockpit radar chimes enabled":"Cockpit chimes muted")},onToggleRecording:A,onTakeSnapshot:V,onOpenMathModal:()=>x(!0)}),M.jsxs("main",{className:"flex-1 min-h-0 p-2 flex gap-2 overflow-hidden relative",children:[ce?M.jsxs(M.Fragment,{children:[M.jsxs("section",{className:"flex-1 min-w-0 min-h-0 flex flex-col gap-2",children:[a==="matrix"&&M.jsxs("div",{className:"flex-1 min-h-0 grid grid-cols-12 grid-rows-12 gap-2",children:[M.jsx("div",{className:"col-span-7 row-span-7 min-h-0",children:M.jsx(_0,{telemetry:s,selectedEntityId:u,onSelectEntity:F,onUpdateConfig:D,onDropVideo:k})}),M.jsx("div",{className:"col-span-5 row-span-7 min-h-0",children:M.jsx(x0,{telemetry:s,selectedEntityId:u,onSelectEntity:F,compact:!0})}),M.jsx("div",{className:"col-span-6 row-span-5 min-h-0",children:M.jsx(um,{telemetry:s,onUpdateConfig:D,onResetInvert:()=>P("/api/depth/reset-invert")})}),M.jsx("div",{className:"col-span-6 row-span-5 min-h-0",children:M.jsx(cm,{telemetry:s,onUpdateConfig:D})})]}),a==="world3d"&&M.jsxs("div",{className:"relative flex-1 min-h-0",children:[M.jsx(x0,{telemetry:s,selectedEntityId:u,onSelectEntity:F}),M.jsxs("div",{className:"absolute bottom-3 right-3 w-[320px] aspect-video rounded-xl overflow-hidden border border-cyan-400/50 shadow-2xl z-20 bg-obsidian-950",children:[M.jsx(qs,{stream:"annotated",className:"w-full h-full",fit:"fill"}),M.jsx("div",{className:"absolute top-1.5 left-1.5 px-1.5 py-0.5 rounded bg-obsidian-950/80 text-[9px] font-mono text-cyan-200 border border-cyan-500/30",children:"LIVE CAMERA PiP"})]})]}),a==="wipe"&&M.jsx("div",{className:"flex-1 min-h-0",children:M.jsx(_0,{telemetry:s,wipeMode:!0,selectedEntityId:u,onSelectEntity:F,onUpdateConfig:D,onDropVideo:k})}),a==="lab"&&M.jsxs("div",{className:"flex-1 min-h-0 grid grid-cols-2 gap-2",children:[M.jsx(um,{telemetry:s,onUpdateConfig:D,onResetInvert:()=>P("/api/depth/reset-invert")}),M.jsx(cm,{telemetry:s,onUpdateConfig:D})]})]}),M.jsx(Ow,{telemetry:s,selectedEntityId:u,onSelectEntity:F,onUpdateConfig:D,onResetMetrics:()=>P("/api/metrics/reset"),onExportReport:B,onOpenOutputFolder:Y,onLoadCustomModel:ee})]}):M.jsxs("div",{className:"flex-1 rounded-2xl glass-panel flex flex-col items-center justify-center gap-4 p-8",children:[M.jsxs("div",{className:"relative",children:[M.jsx("div",{className:"w-16 h-16 rounded-2xl bg-gradient-to-br from-cyan-400 to-indigo-600 flex items-center justify-center shadow-glowCyan",children:M.jsx(A0,{className:"w-8 h-8 text-obsidian-950"})}),M.jsx(Sx,{className:"w-6 h-6 text-cyan-300 animate-spin absolute -bottom-2 -right-2"})]}),M.jsxs("div",{className:"text-center space-y-1",children:[M.jsx("h1",{className:"text-lg font-bold tracking-[0.18em] text-slate-100",children:"AETHER ADAS PERCEPTION STUDIO"}),M.jsx("p",{className:"text-xs font-mono text-cyan-300",children:(s==null?void 0:s.status)||"Connecting to GPU Perception Engine…"}),M.jsxs("p",{className:"text-[11px] font-mono text-slate-500 flex items-center justify-center gap-1.5 pt-1",children:[M.jsx(hf,{className:"w-3.5 h-3.5 text-emerald-400"}),(s==null?void 0:s.gpu_name)||"Initializing CUDA"," · YOLOv8 + Depth Anything V2 + Kalman + BEV"]})]})]}),_&&M.jsx("div",{className:"fixed bottom-16 left-1/2 -translate-x-1/2 z-50 px-4 py-2 rounded-xl bg-obsidian-900/95 border border-cyan-400/60 text-xs font-mono text-cyan-100 shadow-glowCyan backdrop-blur-md",children:_})]}),M.jsx(Zx,{telemetry:s,onPlayback:R,onUpdateConfig:D}),M.jsx(Kx,{open:g,telemetry:s,selectedEntityId:u,onClose:()=>x(!1)})]})}ix.createRoot(document.getElementById("root")).render(M.jsx(M0.StrictMode,{children:M.jsx(Vw,{})}));
