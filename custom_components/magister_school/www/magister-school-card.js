/**
 * @license
 * Copyright 2019 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const e=window,t=e.ShadowRoot&&(void 0===e.ShadyCSS||e.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,i=Symbol(),s=new WeakMap;let r=class{constructor(e,t,s){if(this._$cssResult$=!0,s!==i)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o;const i=this.t;if(t&&void 0===e){const t=void 0!==i&&1===i.length;t&&(e=s.get(i)),void 0===e&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),t&&s.set(i,e))}return e}toString(){return this.cssText}};const a=(e,...t)=>{const s=1===e.length?e[0]:t.reduce((t,i,s)=>t+(e=>{if(!0===e._$cssResult$)return e.cssText;if("number"==typeof e)return e;throw Error("Value passed to 'css' function must be a 'css' function result: "+e+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+e[s+1],e[0]);return new r(s,e,i)},n=t?e=>e:e=>e instanceof CSSStyleSheet?(e=>{let t="";for(const i of e.cssRules)t+=i.cssText;return(e=>new r("string"==typeof e?e:e+"",void 0,i))(t)})(e):e;
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var o;const d=window,l=d.trustedTypes,c=l?l.emptyScript:"",h=d.reactiveElementPolyfillSupport,g={toAttribute(e,t){switch(t){case Boolean:e=e?c:null;break;case Object:case Array:e=null==e?e:JSON.stringify(e)}return e},fromAttribute(e,t){let i=e;switch(t){case Boolean:i=null!==e;break;case Number:i=null===e?null:Number(e);break;case Object:case Array:try{i=JSON.parse(e)}catch(e){i=null}}return i}},p=(e,t)=>t!==e&&(t==t||e==e),v={attribute:!0,type:String,converter:g,reflect:!1,hasChanged:p},u="finalized";let _=class extends HTMLElement{constructor(){super(),this._$Ei=new Map,this.isUpdatePending=!1,this.hasUpdated=!1,this._$El=null,this._$Eu()}static addInitializer(e){var t;this.finalize(),(null!==(t=this.h)&&void 0!==t?t:this.h=[]).push(e)}static get observedAttributes(){this.finalize();const e=[];return this.elementProperties.forEach((t,i)=>{const s=this._$Ep(i,t);void 0!==s&&(this._$Ev.set(s,i),e.push(s))}),e}static createProperty(e,t=v){if(t.state&&(t.attribute=!1),this.finalize(),this.elementProperties.set(e,t),!t.noAccessor&&!this.prototype.hasOwnProperty(e)){const i="symbol"==typeof e?Symbol():"__"+e,s=this.getPropertyDescriptor(e,i,t);void 0!==s&&Object.defineProperty(this.prototype,e,s)}}static getPropertyDescriptor(e,t,i){return{get(){return this[t]},set(s){const r=this[e];this[t]=s,this.requestUpdate(e,r,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)||v}static finalize(){if(this.hasOwnProperty(u))return!1;this[u]=!0;const e=Object.getPrototypeOf(this);if(e.finalize(),void 0!==e.h&&(this.h=[...e.h]),this.elementProperties=new Map(e.elementProperties),this._$Ev=new Map,this.hasOwnProperty("properties")){const e=this.properties,t=[...Object.getOwnPropertyNames(e),...Object.getOwnPropertySymbols(e)];for(const i of t)this.createProperty(i,e[i])}return this.elementStyles=this.finalizeStyles(this.styles),!0}static finalizeStyles(e){const t=[];if(Array.isArray(e)){const i=new Set(e.flat(1/0).reverse());for(const e of i)t.unshift(n(e))}else void 0!==e&&t.push(n(e));return t}static _$Ep(e,t){const i=t.attribute;return!1===i?void 0:"string"==typeof i?i:"string"==typeof e?e.toLowerCase():void 0}_$Eu(){var e;this._$E_=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$Eg(),this.requestUpdate(),null===(e=this.constructor.h)||void 0===e||e.forEach(e=>e(this))}addController(e){var t,i;(null!==(t=this._$ES)&&void 0!==t?t:this._$ES=[]).push(e),void 0!==this.renderRoot&&this.isConnected&&(null===(i=e.hostConnected)||void 0===i||i.call(e))}removeController(e){var t;null===(t=this._$ES)||void 0===t||t.splice(this._$ES.indexOf(e)>>>0,1)}_$Eg(){this.constructor.elementProperties.forEach((e,t)=>{this.hasOwnProperty(t)&&(this._$Ei.set(t,this[t]),delete this[t])})}createRenderRoot(){var i;const s=null!==(i=this.shadowRoot)&&void 0!==i?i:this.attachShadow(this.constructor.shadowRootOptions);return((i,s)=>{t?i.adoptedStyleSheets=s.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet):s.forEach(t=>{const s=document.createElement("style"),r=e.litNonce;void 0!==r&&s.setAttribute("nonce",r),s.textContent=t.cssText,i.appendChild(s)})})(s,this.constructor.elementStyles),s}connectedCallback(){var e;void 0===this.renderRoot&&(this.renderRoot=this.createRenderRoot()),this.enableUpdating(!0),null===(e=this._$ES)||void 0===e||e.forEach(e=>{var t;return null===(t=e.hostConnected)||void 0===t?void 0:t.call(e)})}enableUpdating(e){}disconnectedCallback(){var e;null===(e=this._$ES)||void 0===e||e.forEach(e=>{var t;return null===(t=e.hostDisconnected)||void 0===t?void 0:t.call(e)})}attributeChangedCallback(e,t,i){this._$AK(e,i)}_$EO(e,t,i=v){var s;const r=this.constructor._$Ep(e,i);if(void 0!==r&&!0===i.reflect){const a=(void 0!==(null===(s=i.converter)||void 0===s?void 0:s.toAttribute)?i.converter:g).toAttribute(t,i.type);this._$El=e,null==a?this.removeAttribute(r):this.setAttribute(r,a),this._$El=null}}_$AK(e,t){var i;const s=this.constructor,r=s._$Ev.get(e);if(void 0!==r&&this._$El!==r){const e=s.getPropertyOptions(r),a="function"==typeof e.converter?{fromAttribute:e.converter}:void 0!==(null===(i=e.converter)||void 0===i?void 0:i.fromAttribute)?e.converter:g;this._$El=r,this[r]=a.fromAttribute(t,e.type),this._$El=null}}requestUpdate(e,t,i){let s=!0;void 0!==e&&(((i=i||this.constructor.getPropertyOptions(e)).hasChanged||p)(this[e],t)?(this._$AL.has(e)||this._$AL.set(e,t),!0===i.reflect&&this._$El!==e&&(void 0===this._$EC&&(this._$EC=new Map),this._$EC.set(e,i))):s=!1),!this.isUpdatePending&&s&&(this._$E_=this._$Ej())}async _$Ej(){this.isUpdatePending=!0;try{await this._$E_}catch(e){Promise.reject(e)}const e=this.scheduleUpdate();return null!=e&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){var e;if(!this.isUpdatePending)return;this.hasUpdated,this._$Ei&&(this._$Ei.forEach((e,t)=>this[t]=e),this._$Ei=void 0);let t=!1;const i=this._$AL;try{t=this.shouldUpdate(i),t?(this.willUpdate(i),null===(e=this._$ES)||void 0===e||e.forEach(e=>{var t;return null===(t=e.hostUpdate)||void 0===t?void 0:t.call(e)}),this.update(i)):this._$Ek()}catch(e){throw t=!1,this._$Ek(),e}t&&this._$AE(i)}willUpdate(e){}_$AE(e){var t;null===(t=this._$ES)||void 0===t||t.forEach(e=>{var t;return null===(t=e.hostUpdated)||void 0===t?void 0:t.call(e)}),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$Ek(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$E_}shouldUpdate(e){return!0}update(e){void 0!==this._$EC&&(this._$EC.forEach((e,t)=>this._$EO(t,this[t],e)),this._$EC=void 0),this._$Ek()}updated(e){}firstUpdated(e){}};
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
var f;_[u]=!0,_.elementProperties=new Map,_.elementStyles=[],_.shadowRootOptions={mode:"open"},null==h||h({ReactiveElement:_}),(null!==(o=d.reactiveElementVersions)&&void 0!==o?o:d.reactiveElementVersions=[]).push("1.6.3");const m=window,$=m.trustedTypes,w=$?$.createPolicy("lit-html",{createHTML:e=>e}):void 0,b="$lit$",y=`lit$${(Math.random()+"").slice(9)}$`,x="?"+y,k=`<${x}>`,A=document,j=()=>A.createComment(""),S=e=>null===e||"object"!=typeof e&&"function"!=typeof e,C=Array.isArray,E="[ \t\n\f\r]",W=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,L=/-->/g,O=/>/g,z=RegExp(`>|${E}(?:([^\\s"'>=/]+)(${E}*=${E}*(?:[^ \t\n\f\r"'\`<>=]|("|')|))|$)`,"g"),R=/'/g,N=/"/g,H=/^(?:script|style|textarea|title)$/i,T=(e=>(t,...i)=>({_$litType$:e,strings:t,values:i}))(1),U=Symbol.for("lit-noChange"),M=Symbol.for("lit-nothing"),P=new WeakMap,D=A.createTreeWalker(A,129,null,!1);function G(e,t){if(!Array.isArray(e)||!e.hasOwnProperty("raw"))throw Error("invalid template strings array");return void 0!==w?w.createHTML(t):t}const V=(e,t)=>{const i=e.length-1,s=[];let r,a=2===t?"<svg>":"",n=W;for(let t=0;t<i;t++){const i=e[t];let o,d,l=-1,c=0;for(;c<i.length&&(n.lastIndex=c,d=n.exec(i),null!==d);)c=n.lastIndex,n===W?"!--"===d[1]?n=L:void 0!==d[1]?n=O:void 0!==d[2]?(H.test(d[2])&&(r=RegExp("</"+d[2],"g")),n=z):void 0!==d[3]&&(n=z):n===z?">"===d[0]?(n=null!=r?r:W,l=-1):void 0===d[1]?l=-2:(l=n.lastIndex-d[2].length,o=d[1],n=void 0===d[3]?z:'"'===d[3]?N:R):n===N||n===R?n=z:n===L||n===O?n=W:(n=z,r=void 0);const h=n===z&&e[t+1].startsWith("/>")?" ":"";a+=n===W?i+k:l>=0?(s.push(o),i.slice(0,l)+b+i.slice(l)+y+h):i+y+(-2===l?(s.push(void 0),t):h)}return[G(e,a+(e[i]||"<?>")+(2===t?"</svg>":"")),s]};class I{constructor({strings:e,_$litType$:t},i){let s;this.parts=[];let r=0,a=0;const n=e.length-1,o=this.parts,[d,l]=V(e,t);if(this.el=I.createElement(d,i),D.currentNode=this.el.content,2===t){const e=this.el.content,t=e.firstChild;t.remove(),e.append(...t.childNodes)}for(;null!==(s=D.nextNode())&&o.length<n;){if(1===s.nodeType){if(s.hasAttributes()){const e=[];for(const t of s.getAttributeNames())if(t.endsWith(b)||t.startsWith(y)){const i=l[a++];if(e.push(t),void 0!==i){const e=s.getAttribute(i.toLowerCase()+b).split(y),t=/([.?@])?(.*)/.exec(i);o.push({type:1,index:r,name:t[2],strings:e,ctor:"."===t[1]?F:"?"===t[1]?Q:"@"===t[1]?Y:Z})}else o.push({type:6,index:r})}for(const t of e)s.removeAttribute(t)}if(H.test(s.tagName)){const e=s.textContent.split(y),t=e.length-1;if(t>0){s.textContent=$?$.emptyScript:"";for(let i=0;i<t;i++)s.append(e[i],j()),D.nextNode(),o.push({type:2,index:++r});s.append(e[t],j())}}}else if(8===s.nodeType)if(s.data===x)o.push({type:2,index:r});else{let e=-1;for(;-1!==(e=s.data.indexOf(y,e+1));)o.push({type:7,index:r}),e+=y.length-1}r++}}static createElement(e,t){const i=A.createElement("template");return i.innerHTML=e,i}}function B(e,t,i=e,s){var r,a,n,o;if(t===U)return t;let d=void 0!==s?null===(r=i._$Co)||void 0===r?void 0:r[s]:i._$Cl;const l=S(t)?void 0:t._$litDirective$;return(null==d?void 0:d.constructor)!==l&&(null===(a=null==d?void 0:d._$AO)||void 0===a||a.call(d,!1),void 0===l?d=void 0:(d=new l(e),d._$AT(e,i,s)),void 0!==s?(null!==(n=(o=i)._$Co)&&void 0!==n?n:o._$Co=[])[s]=d:i._$Cl=d),void 0!==d&&(t=B(e,d._$AS(e,t.values),d,s)),t}class K{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){var t;const{el:{content:i},parts:s}=this._$AD,r=(null!==(t=null==e?void 0:e.creationScope)&&void 0!==t?t:A).importNode(i,!0);D.currentNode=r;let a=D.nextNode(),n=0,o=0,d=s[0];for(;void 0!==d;){if(n===d.index){let t;2===d.type?t=new q(a,a.nextSibling,this,e):1===d.type?t=new d.ctor(a,d.name,d.strings,this,e):6===d.type&&(t=new X(a,this,e)),this._$AV.push(t),d=s[++o]}n!==(null==d?void 0:d.index)&&(a=D.nextNode(),n++)}return D.currentNode=A,r}v(e){let t=0;for(const i of this._$AV)void 0!==i&&(void 0!==i.strings?(i._$AI(e,i,t),t+=i.strings.length-2):i._$AI(e[t])),t++}}class q{constructor(e,t,i,s){var r;this.type=2,this._$AH=M,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=i,this.options=s,this._$Cp=null===(r=null==s?void 0:s.isConnected)||void 0===r||r}get _$AU(){var e,t;return null!==(t=null===(e=this._$AM)||void 0===e?void 0:e._$AU)&&void 0!==t?t:this._$Cp}get parentNode(){let e=this._$AA.parentNode;const t=this._$AM;return void 0!==t&&11===(null==e?void 0:e.nodeType)&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=B(this,e,t),S(e)?e===M||null==e||""===e?(this._$AH!==M&&this._$AR(),this._$AH=M):e!==this._$AH&&e!==U&&this._(e):void 0!==e._$litType$?this.g(e):void 0!==e.nodeType?this.$(e):(e=>C(e)||"function"==typeof(null==e?void 0:e[Symbol.iterator]))(e)?this.T(e):this._(e)}k(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}$(e){this._$AH!==e&&(this._$AR(),this._$AH=this.k(e))}_(e){this._$AH!==M&&S(this._$AH)?this._$AA.nextSibling.data=e:this.$(A.createTextNode(e)),this._$AH=e}g(e){var t;const{values:i,_$litType$:s}=e,r="number"==typeof s?this._$AC(e):(void 0===s.el&&(s.el=I.createElement(G(s.h,s.h[0]),this.options)),s);if((null===(t=this._$AH)||void 0===t?void 0:t._$AD)===r)this._$AH.v(i);else{const e=new K(r,this),t=e.u(this.options);e.v(i),this.$(t),this._$AH=e}}_$AC(e){let t=P.get(e.strings);return void 0===t&&P.set(e.strings,t=new I(e)),t}T(e){C(this._$AH)||(this._$AH=[],this._$AR());const t=this._$AH;let i,s=0;for(const r of e)s===t.length?t.push(i=new q(this.k(j()),this.k(j()),this,this.options)):i=t[s],i._$AI(r),s++;s<t.length&&(this._$AR(i&&i._$AB.nextSibling,s),t.length=s)}_$AR(e=this._$AA.nextSibling,t){var i;for(null===(i=this._$AP)||void 0===i||i.call(this,!1,!0,t);e&&e!==this._$AB;){const t=e.nextSibling;e.remove(),e=t}}setConnected(e){var t;void 0===this._$AM&&(this._$Cp=e,null===(t=this._$AP)||void 0===t||t.call(this,e))}}class Z{constructor(e,t,i,s,r){this.type=1,this._$AH=M,this._$AN=void 0,this.element=e,this.name=t,this._$AM=s,this.options=r,i.length>2||""!==i[0]||""!==i[1]?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=M}get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}_$AI(e,t=this,i,s){const r=this.strings;let a=!1;if(void 0===r)e=B(this,e,t,0),a=!S(e)||e!==this._$AH&&e!==U,a&&(this._$AH=e);else{const s=e;let n,o;for(e=r[0],n=0;n<r.length-1;n++)o=B(this,s[i+n],t,n),o===U&&(o=this._$AH[n]),a||(a=!S(o)||o!==this._$AH[n]),o===M?e=M:e!==M&&(e+=(null!=o?o:"")+r[n+1]),this._$AH[n]=o}a&&!s&&this.j(e)}j(e){e===M?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,null!=e?e:"")}}class F extends Z{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===M?void 0:e}}const J=$?$.emptyScript:"";class Q extends Z{constructor(){super(...arguments),this.type=4}j(e){e&&e!==M?this.element.setAttribute(this.name,J):this.element.removeAttribute(this.name)}}class Y extends Z{constructor(e,t,i,s,r){super(e,t,i,s,r),this.type=5}_$AI(e,t=this){var i;if((e=null!==(i=B(this,e,t,0))&&void 0!==i?i:M)===U)return;const s=this._$AH,r=e===M&&s!==M||e.capture!==s.capture||e.once!==s.once||e.passive!==s.passive,a=e!==M&&(s===M||r);r&&this.element.removeEventListener(this.name,this,s),a&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){var t,i;"function"==typeof this._$AH?this._$AH.call(null!==(i=null===(t=this.options)||void 0===t?void 0:t.host)&&void 0!==i?i:this.element,e):this._$AH.handleEvent(e)}}class X{constructor(e,t,i){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(e){B(this,e)}}const ee=m.litHtmlPolyfillSupport;null==ee||ee(I,q),(null!==(f=m.litHtmlVersions)&&void 0!==f?f:m.litHtmlVersions=[]).push("2.8.0");
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
var te,ie;let se=class extends _{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){var e,t;const i=super.createRenderRoot();return null!==(e=(t=this.renderOptions).renderBefore)&&void 0!==e||(t.renderBefore=i.firstChild),i}update(e){const t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=((e,t,i)=>{var s,r;const a=null!==(s=null==i?void 0:i.renderBefore)&&void 0!==s?s:t;let n=a._$litPart$;if(void 0===n){const e=null!==(r=null==i?void 0:i.renderBefore)&&void 0!==r?r:null;a._$litPart$=n=new q(t.insertBefore(j(),e),e,void 0,null!=i?i:{})}return n._$AI(e),n})(t,this.renderRoot,this.renderOptions)}connectedCallback(){var e;super.connectedCallback(),null===(e=this._$Do)||void 0===e||e.setConnected(!0)}disconnectedCallback(){var e;super.disconnectedCallback(),null===(e=this._$Do)||void 0===e||e.setConnected(!1)}render(){return U}};se.finalized=!0,se._$litElement$=!0,null===(te=globalThis.litElementHydrateSupport)||void 0===te||te.call(globalThis,{LitElement:se});const re=globalThis.litElementPolyfillSupport;null==re||re({LitElement:se}),(null!==(ie=globalThis.litElementVersions)&&void 0!==ie?ie:globalThis.litElementVersions=[]).push("3.3.3");
/**
 * @license
 * Copyright 2020 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */
const ae=2;
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */class ne{constructor(e){}get _$AU(){return this._$AM._$AU}_$AT(e,t,i){this._$Ct=e,this._$AM=t,this._$Ci=i}_$AS(e,t){return this.update(e,t)}update(e,t){return this.render(...t)}}
/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */const oe=(e,t)=>{var i,s;const r=e._$AN;if(void 0===r)return!1;for(const e of r)null===(s=(i=e)._$AO)||void 0===s||s.call(i,t,!1),oe(e,t);return!0},de=e=>{let t,i;do{if(void 0===(t=e._$AM))break;i=t._$AN,i.delete(e),e=t}while(0===(null==i?void 0:i.size))},le=e=>{for(let t;t=e._$AM;e=t){let i=t._$AN;if(void 0===i)t._$AN=i=new Set;else if(i.has(e))break;i.add(e),ge(t)}};function ce(e){void 0!==this._$AN?(de(this),this._$AM=e,le(this)):this._$AM=e}function he(e,t=!1,i=0){const s=this._$AH,r=this._$AN;if(void 0!==r&&0!==r.size)if(t)if(Array.isArray(s))for(let e=i;e<s.length;e++)oe(s[e],!1),de(s[e]);else null!=s&&(oe(s,!1),de(s));else oe(this,e)}const ge=e=>{var t,i,s,r;e.type==ae&&(null!==(t=(s=e)._$AP)&&void 0!==t||(s._$AP=he),null!==(i=(r=e)._$AQ)&&void 0!==i||(r._$AQ=ce))};class pe extends ne{constructor(){super(...arguments),this._$AN=void 0}_$AT(e,t,i){super._$AT(e,t,i),le(this),this.isConnected=e._$AU}_$AO(e,t=!0){var i,s;e!==this.isConnected&&(this.isConnected=e,e?null===(i=this.reconnected)||void 0===i||i.call(this):null===(s=this.disconnected)||void 0===s||s.call(this)),t&&(oe(this,e),de(this))}setValue(e){if((e=>void 0===e.strings)(this._$Ct))this._$Ct._$AI(e,this);else{const t=[...this._$Ct._$AH];t[this._$Ci]=e,this._$Ct._$AI(t,this,0)}}disconnected(){}reconnected(){}}const ve=new WeakMap,ue=(e=>(...t)=>({_$litDirective$:e,values:t}))(class extends pe{render(e){return M}update(e,[t]){var i;const s=t!==this.G;return s&&void 0!==this.G&&this.ot(void 0),(s||this.rt!==this.lt)&&(this.G=t,this.dt=null===(i=e.options)||void 0===i?void 0:i.host,this.ot(this.lt=e.element)),M}ot(e){var t;if("function"==typeof this.G){const i=null!==(t=this.dt)&&void 0!==t?t:globalThis;let s=ve.get(i);void 0===s&&(s=new WeakMap,ve.set(i,s)),void 0!==s.get(this.G)&&this.G.call(this.dt,void 0),s.set(this.G,e),void 0!==e&&this.G.call(this.dt,e)}else this.G.value=e}get rt(){var e,t,i;return"function"==typeof this.G?null===(t=ve.get(null!==(e=this.dt)&&void 0!==e?e:globalThis))||void 0===t?void 0:t.get(this.G):null===(i=this.G)||void 0===i?void 0:i.value}disconnected(){this.rt===this.lt&&this.ot(void 0)}reconnected(){this.ot(this.lt)}});class _e extends se{static properties={hass:{},config:{},_data:{state:!0},_kindNaam:{state:!0}};static styles=a`
    :host {
      display: block;
      width: 100%;
    }
    
    .card {
      padding: 20px;
      background: var(--card-background-color);
      border-radius: var(--ha-card-border-radius, 12px);
      box-shadow: var(--ha-card-box-shadow, 0px 2px 4px rgba(0,0,0,0.1));
      width: 100%;
      box-sizing: border-box;
    }
    
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 20px;
      flex-wrap: wrap;
      gap: 16px;
    }
    
    .header h1 {
      margin: 0;
      font-size: 1.8em;
      color: var(--primary-text-color);
      flex-grow: 1;
    }
    
    .kind-info {
      background: linear-gradient(135deg, var(--primary-color), var(--accent-color));
      color: white;
      padding: 12px 20px;
      border-radius: 10px;
      margin-bottom: 20px;
    }
    
    .kind-info h2 {
      margin: 0;
      font-size: 1.4em;
    }
    
    .kind-meta {
      display: flex;
      gap: 16px;
      margin-top: 8px;
      font-size: 0.9em;
      opacity: 0.9;
    }
    
    .layout-selector {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    
    .layout-btn {
      padding: 10px 16px;
      border: 1px solid var(--primary-color);
      background: transparent;
      color: var(--primary-color);
      border-radius: 8px;
      cursor: pointer;
      font-size: 0.9em;
      transition: all 0.3s ease;
    }
    
    .layout-btn:hover {
      background: var(--primary-color);
      color: white;
      transform: translateY(-2px);
    }
    
    .layout-btn.active {
      background: var(--primary-color);
      color: white;
      box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    
    /* Responsive Grid Layouts */
    .grid-1 { 
      display: grid; 
      grid-template-columns: 1fr; 
      gap: 20px; 
      width: 100%;
    }
    
    .grid-2 { 
      display: grid; 
      grid-template-columns: repeat(2, 1fr); 
      gap: 20px; 
      width: 100%;
    }
    
    .grid-3 { 
      display: grid; 
      grid-template-columns: repeat(3, 1fr); 
      gap: 20px; 
      width: 100%;
    }
    
    .grid-4 { 
      display: grid; 
      grid-template-columns: repeat(4, 1fr); 
      gap: 20px; 
      width: 100%;
    }
    
    .grid-5 { 
      display: grid; 
      grid-template-columns: repeat(5, 1fr); 
      gap: 20px; 
      width: 100%;
    }
    
    .grid-6 { 
      display: grid; 
      grid-template-columns: repeat(6, 1fr); 
      gap: 20px; 
      width: 100%;
    }
    
    .grid-auto { 
      display: grid; 
      grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); 
      gap: 20px; 
      width: 100%;
    }

    /* Custom Column Layout */
    .column-container {
      display: flex;
      gap: 20px;
      width: 100%;
    }

    .column {
      display: flex;
      flex-direction: column;
      gap: 20px;
      flex: 1;
      min-width: 0;
    }

    .widget-slot {
      min-width: 0;
    }

    @media (max-width: 1200px) {
      .column-container {
        flex-wrap: wrap;
      }
      
      .column {
        flex: 1 1 calc(50% - 10px);
        min-width: 300px;
      }
    }

    @media (max-width: 768px) {
      .column-container {
        flex-direction: column;
      }
      
      .column {
        flex: 1 1 100%;
        min-width: 100%;
      }
    }
    
    @media (max-width: 1200px) {
      .grid-3 {
        grid-template-columns: repeat(2, 1fr);
      }
      
      .grid-4,
      .grid-5,
      .grid-6 {
        grid-template-columns: repeat(3, 1fr);
      }
    }
    
    @media (max-width: 768px) {
      .card {
        padding: 16px;
      }
      
      .header {
        flex-direction: column;
        align-items: flex-start;
      }
      
      .header h1 {
        font-size: 1.5em;
      }
      
      .layout-selector {
        width: 100%;
        justify-content: center;
      }
      
      .grid-2,
      .grid-3,
      .grid-4,
      .grid-5,
      .grid-6 {
        grid-template-columns: 1fr;
      }
      
      .grid-auto {
        grid-template-columns: 1fr;
      }
      
      .kind-meta {
        flex-direction: column;
        gap: 4px;
      }
    }
    
    @media (max-width: 480px) {
      .card {
        padding: 12px;
      }
      
      .layout-btn {
        padding: 8px 12px;
        font-size: 0.8em;
      }
    }
    
    /* Widget Styling */
    .widget {
      background: var(--secondary-background-color);
      border-radius: 12px;
      padding: 20px;
      border-left: 6px solid var(--primary-color);
      box-shadow: 0 2px 8px rgba(0,0,0,0.1);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
      height: fit-content;
      min-height: 200px;
      display: flex;
      flex-direction: column;
    }
    
    .widget:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    }
    
    .widget-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 16px;
      padding-bottom: 12px;
      border-bottom: 2px solid var(--divider-color);
    }
    
    .widget-title {
      font-size: 1.3em;
      font-weight: bold;
      color: var(--primary-text-color);
      margin: 0;
    }
    
    .widget-icon {
      font-size: 1.4em;
      background: var(--primary-color);
      color: white;
      width: 32px;
      height: 32px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
    }
    
    .widget-content {
      flex-grow: 1;
      overflow-y: var(--magister-widget-overflow, auto);
      max-height: var(--magister-widget-height, 400px);
    }
    
    /* Specifieke Widget Styles */
    .cijfer-item, .afspraak-item, .opdracht-item, .mededeling-item {
      padding: 12px;
      border-left: 4px solid var(--accent-color);
      margin-bottom: 12px;
      background: var(--primary-background-color);
      border-radius: 8px;
      transition: background-color 0.2s ease;
    }
    
    .cijfer-item:hover, .afspraak-item:hover, .opdracht-item:hover {
      background: var(--secondary-background-color);
    }

    /* Huidige les */
    .afspraak-item.les-nu {
      border-left-color: var(--success-color, #2e7d32);
      background: rgba(46, 125, 50, 0.15);
    }

    .afspraak-item.les-nu .nu-label {
      display: inline-flex;
      align-items: center;
      background: var(--success-color, #2e7d32);
      color: white;
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 0.78em;
      font-weight: bold;
      margin-bottom: 4px;
    }

    /* Uitval styling */
    .afspraak-item.uitval {
      border-left-color: var(--error-color, #f44336);
      background: rgba(244, 67, 54, 0.08);
      opacity: 0.85;
      position: relative;
    }

    .afspraak-item.uitval .uitval-label {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: var(--error-color, #f44336);
      color: white;
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 0.78em;
      font-weight: bold;
      margin-bottom: 4px;
      letter-spacing: 0.04em;
    }

    .afspraak-item.uitval .les-tijd,
    .afspraak-item.uitval .les-omschrijving {
      text-decoration: line-through;
      opacity: 0.6;
    }

    /* Gewijzigd styling */
    .afspraak-item.gewijzigd {
      border-left-color: var(--warning-color, #ff9800);
      background: rgba(255, 152, 0, 0.08);
      position: relative;
    }

    .afspraak-item.gewijzigd .uitval-label {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: var(--warning-color, #ff9800);
      color: white;
      padding: 2px 8px;
      border-radius: 10px;
      font-size: 0.78em;
      font-weight: bold;
      margin-bottom: 4px;
      letter-spacing: 0.04em;
    }
    
    .vak { 
      font-weight: bold; 
      font-size: 1.1em;
    }
    
    .waarde { 
      font-size: 1.3em; 
      color: var(--accent-color);
      font-weight: bold;
    }
    
    .cijfer-item .wf {
      font-size: 0.85em;
      opacity: 0.75;
      margin-left: 4px;
    }
    
    .tijd { 
      font-size: 0.9em; 
      color: var(--secondary-text-color);
      margin-top: 4px;
    }
    
    .empty-state {
      text-align: center;
      color: var(--secondary-text-color);
      font-style: italic;
      padding: 40px 20px;
      font-size: 1.1em;
    }
    
    /* Scrollbar styling */
    .widget-content::-webkit-scrollbar {
      width: 6px;
    }
    
    .widget-content::-webkit-scrollbar-track {
      background: var(--secondary-background-color);
      border-radius: 3px;
    }
    
    .widget-content::-webkit-scrollbar-thumb {
      background: var(--primary-color);
      border-radius: 3px;
    }
    
    .widget-content::-webkit-scrollbar-thumb:hover {
      background: var(--accent-color);
    }
    
    /* Badge voor belangrijke items */
    .badge {
      background: var(--error-color);
      color: white;
      padding: 2px 8px;
      border-radius: 12px;
      font-size: 0.8em;
      margin-left: 8px;
    }
    
    .badge-warning {
      background: var(--warning-color);
    }

    .badge-boeking {
      background: var(--disabled-text-color, #9e9e9e);
      opacity: 0.9;
    }

    .afspraak-item.boeking {
      border-left-color: var(--disabled-text-color, #9e9e9e);
      opacity: 0.85;
    }
    
    .badge-success {
      background: var(--success-color);
    }

    .schoolweek-row {
      display: grid;
      grid-template-columns: minmax(90px, 1fr) minmax(120px, 1fr);
      gap: 12px;
      align-items: center;
      padding: 10px 0;
      border-bottom: 1px solid var(--divider-color);
    }

    .schoolweek-row:last-child {
      border-bottom: 0;
    }

    .schoolweek-day {
      color: var(--primary-text-color);
      font-weight: 600;
    }

    .schoolweek-time {
      color: var(--secondary-text-color);
      text-align: right;
    }
  `;constructor(){super(),this._data=null,this._kindNaam="",this._layout="grid-auto",this._roosterRefs=Object.fromEntries(["vandaag","meta","morgen","wijzigingen"].map(e=>{let t;return[e,e=>{t&&this._huidigeLesObserver&&this._huidigeLesObserver.unobserve(t),t=e,t&&this._huidigeLesObserver&&this._huidigeLesObserver.observe(t)}]}))}setConfig(e){this.config={layout:"auto",show_widgets:["stats","schooltijden","volgende_schooldag","rooster_vandaag","huiswerk","cijfers","voortgangscijfers","opdrachten"],widget_columns:null,widget_height:400,widget_heights:{},hide_layout_selector:!1,hide_kind_info:!1,hide_boekingen:!1,...e},this._layout=this._normalizeLayout(this.config.layout)}_normalizeLayout(e){if(!e||"auto"===e)return"grid-auto";return["grid-1","grid-2","grid-3","grid-4","grid-5","grid-6","grid-auto"].includes(e)?e:"grid-auto"}connectedCallback(){const e=new IntersectionObserver(t=>{this._huidigeLesObserver===e&&this.isConnected&&t.forEach(t=>{t.isIntersecting&&t.target.isConnected&&(e.unobserve(t.target),this._scrollNaarHuidigeLes(t.target))})});this._huidigeLesObserver=e,super.connectedCallback(),this._fetchData()}disconnectedCallback(){super.disconnectedCallback(),this._huidigeLesObserver&&(this._huidigeLesObserver.disconnect(),this._huidigeLesObserver=null)}_parseTijd(e){if(!e)return null;const t=new Date(e.replace(" ","T"));return isNaN(t.getTime())?null:t}_isHuidigeLes(e){if(!e||e.is_uitval||e.duurt_hele_dag)return!1;const t=this._parseTijd(e.start),i=this._parseTijd(e.einde);if(!t||!i)return!1;const s=new Date;return t<=s&&s<i}_scrollNaarHuidigeLes(e){if(!this.isConnected)return;const t=this._getVandaag(),i=new Date,s=[...e.querySelectorAll(".afspraak-item[data-start]")],r=s.find(e=>e.classList.contains("les-nu"))||s.find(e=>{if(e.classList.contains("uitval"))return!1;const s=this._parseTijd(e.dataset.start);return s&&this._getLocaleDateStr(e.dataset.start)===t&&s>i});if(!r)return;const a=r.getBoundingClientRect().top-e.getBoundingClientRect().top;e.scrollTo({top:e.scrollTop+a-4,behavior:"auto"})}getCardSize(){return 8}getGridOptions(){return{columns:12,rows:"auto",min_columns:3,min_rows:1}}_fetchData(){if(!this.hass)return;const e=this.hass.states[this.config.entity];e&&(this._data=e.attributes,this._extractKindInfo())}_extractKindInfo(){if(!this._data)return;const e=this.config.entity||"";this._kindNaam=this._data.naam||this._data.kind_naam||e.replace("sensor.magister_","").replace(/_/g," ")}_formatTijd(e){if(!e)return"";const t=e.replace(" ","T"),i=new Date(t);return isNaN(i.getTime())?e.substr(11,5):i.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit",hour12:!1})}_getLocaleDateStr(e){return e?e.substr(0,10):""}_getVandaag(){return(new Date).toLocaleDateString("en-CA")}_getMorgen(){const e=new Date;return e.setDate(e.getDate()+1),e.toLocaleDateString("en-CA")}_setLayout(e){this._layout=e}render(){if(!this._data)return T`
        <div class="card">
          <div class="empty-state">📚 School data laden...</div>
        </div>
      `;const e=this.config.widget_columns&&Object.keys(this.config.widget_columns).length>0;return T`
      <div class="card">
        <div class="header">
          <h1>🏫 School Dashboard</h1>
          ${e||this.config.hide_layout_selector?"":T`
            <div class="layout-selector">
              <button class="layout-btn ${"grid-1"===this._layout?"active":""}" 
                      @click=${()=>this._setLayout("grid-1")}>1 Kolom</button>
              <button class="layout-btn ${"grid-2"===this._layout?"active":""}" 
                      @click=${()=>this._setLayout("grid-2")}>2 Kolommen</button>
              <button class="layout-btn ${"grid-3"===this._layout?"active":""}" 
                      @click=${()=>this._setLayout("grid-3")}>3 Kolommen</button>
              <button class="layout-btn ${"grid-auto"===this._layout?"active":""}" 
                      @click=${()=>this._setLayout("grid-auto")}>Auto Fit</button>
            </div>
          `}
        </div>
        
        ${this.config.hide_kind_info?"":this._renderKindInfo()}
        
        ${e?this._renderColumnLayout():T`
          <div class="${this._layout}">
            ${this._renderWidgets()}
          </div>
        `}
      </div>
    `}_renderKindInfo(){return this._kindNaam?T`
      <div class="kind-info">
        <h2>${this._kindNaam}</h2>
        <div class="kind-meta">
          ${this._data.klas?T`<span>🏫 Klas: ${this._data.klas}</span>`:""}
          ${this._data.profiel?T`<span>🧭 Profiel: ${this._data.profiel}</span>`:""}
          <span>🕒 Laatste update: ${this.hass.states[this.config.entity].state}</span>
        </div>
      </div>
    `:T``}_renderColumnLayout(){const e=this.config.widget_columns,t=Object.keys(e).sort();return T`
      <div class="column-container">
        ${t.map(t=>T`
          <div class="column">
            ${this._renderWidgetsForColumn(e[t])}
          </div>
        `)}
      </div>
    `}_renderWidgetsForColumn(e){return e&&Array.isArray(e)?e.map(e=>this._getWidgetByName(e)).filter(e=>e):[]}_getWidgetByName(e){switch(e){case"stats":return this._renderStatsWidget();case"schooltijden":return this._renderSchooltijdenWidget();case"week_schooltijden":return this._renderWeekSchooltijdenWidget();case"volgende_schooldag":return this._renderVolgendeSchooldagWidget();case"volgende_les":return this._renderVolgendeLesWidget();case"rooster_vandaag":return this._renderRoosterWidget();case"rooster_meta":return this._renderRoosterMetaWidget();case"rooster_morgen":return this._renderRoosterMorgenWidget();case"huiswerk":return this._renderHuiswerkWidget();case"cijfers":return this._renderCijfersWidget();case"voortgangscijfers":return this._renderVoortgangscijfersWidget();case"opdrachten":return this._renderOpdrachtenWidget();case"absenties":return this._renderAbsentiesWidget();case"wijzigingen":return this._renderWijzigingenWidget();case"aanmeldingen":return this._renderAanmeldingenWidget();case"activiteiten":return this._renderActiviteitenWidget();default:return null}}_renderWidgets(){const e=this.config.show_widgets||["stats","schooltijden","volgende_schooldag","rooster_vandaag","huiswerk","cijfers","voortgangscijfers","opdrachten"],t=[],i={stats:()=>this._renderStatsWidget(),schooltijden:()=>this._renderSchooltijdenWidget(),week_schooltijden:()=>this._renderWeekSchooltijdenWidget(),volgende_schooldag:()=>this._renderVolgendeSchooldagWidget(),volgende_les:()=>this._renderVolgendeLesWidget(),rooster_vandaag:()=>this._renderRoosterWidget(),rooster_meta:()=>this._renderRoosterMetaWidget(),rooster_morgen:()=>this._renderRoosterMorgenWidget(),huiswerk:()=>this._renderHuiswerkWidget(),cijfers:()=>this._renderCijfersWidget(),voortgangscijfers:()=>this._renderVoortgangscijfersWidget(),opdrachten:()=>this._renderOpdrachtenWidget(),absenties:()=>this._renderAbsentiesWidget(),wijzigingen:()=>this._renderWijzigingenWidget(),aanmeldingen:()=>this._renderAanmeldingenWidget(),activiteiten:()=>this._renderActiviteitenWidget()};for(const s of e)i[s]&&t.push(T`
          <div class="widget-slot" style="${this._widgetHeightStyle(s)}">
            ${i[s]()}
          </div>
        `);return t}_widgetHeightStyle(e){const t=this.config.widget_heights||{};let i=Object.prototype.hasOwnProperty.call(t,e)?t[e]:this.config.widget_height;if(null==i||""===i||"auto"===i||"none"===i)return"--magister-widget-height: none; --magister-widget-overflow: visible;";"number"==typeof i&&(i=`${i}px`);const s=String(i).replace(/[^0-9a-zA-Z%. -]/g,"");return s?`--magister-widget-height: ${s}; --magister-widget-overflow: auto;`:"--magister-widget-height: 400px; --magister-widget-overflow: auto;"}_isBoeking(e){return"boeking"===e.categorie}_visibleAfspraken(e){return this.config&&this.config.hide_boekingen?e.filter(e=>!this._isBoeking(e)):e}_renderAfspraakItem(e){const t=!0===e.is_uitval,i=!t&&!0===e.was_afwijkend,s=this._isBoeking(e),r=this._isHuidigeLes(e);return T`
      <div class="afspraak-item ${t?"uitval":""} ${i?"gewijzigd":""} ${s?"boeking":""} ${r?"les-nu":""}"
           data-start=${e.start||""}>
        ${r?T`<div class="nu-label">▶ Nu bezig</div>`:""}
        ${t?T`<div class="uitval-label">🚫 Vervallen</div>`:""}
        ${i?T`<div class="uitval-label">🔄 Gewijzigd</div>`:""}
        <div class="les-tijd">
          <strong>${this._formatTijd(e.start)} - ${this._formatTijd(e.einde)}</strong>
          ${s?T`<span class="badge badge-boeking">📌 Boeking</span>`:""}
          ${e.is_online?T`<span class="badge badge-success">💻 Online</span>`:""}
          ${e.duurt_hele_dag?T`<span class="badge badge-warning">🕐 Hele dag</span>`:""}
        </div>
        <div class="les-omschrijving">${e.omschrijving}</div>
        ${e.opmerking?T`<div class="tijd">💬 ${e.opmerking}</div>`:""}
        ${e.lokaal?T`<div class="tijd">📍 ${e.lokaal}</div>`:""}
        ${e.is_huiswerk?T`<span class="badge">HW</span>`:""}
      </div>
    `}_renderRoosterInhoud(e,t,i){if(!e.length)return T`<div class="widget-content"><div class="empty-state">${i}</div></div>`;const s=e.map(e=>this._renderAfspraakItem(e));return T`<div class="widget-content" ${ue(this._roosterRefs[t])}>${s}</div>`}_renderRoosterWidget(){const e=this._visibleAfspraken(this._data.afspraken||[]),t=this._getVandaag(),i=e.filter(e=>this._getLocaleDateStr(e.start)===t);return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📅 Rooster Vandaag</h3>
          <span class="widget-icon">${i.length}</span>
        </div>
        ${this._renderRoosterInhoud(i,"vandaag","Geen lessen vandaag 🎉")}
      </div>
    `}_nextSchoolDay(e){const t=(e||[]).filter(e=>"Les"===e.soort&&!e.is_uitval&&e.start&&"00:00:00"!==e.start.substr(11,8)),i=this._getVandaag(),s=[...new Set(t.map(e=>this._getLocaleDateStr(e.start)).filter(Boolean))].sort();return s.find(e=>e>=i)||null}_renderRoosterMetaWidget(){const e=this._visibleAfspraken(this._data.afspraken||[]),t=this._nextSchoolDay(e),i=t?e.filter(e=>this._getLocaleDateStr(e.start)===t):[],s=this._getVandaag(),r=this._getMorgen();let a;return a=t?t===s?"📅 Rooster (Vandaag)":t===r?"📅 Rooster (Morgen)":`📅 Rooster (${t})`:"📅 Rooster",T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">${a}</h3>
          <span class="widget-icon">${i.length}</span>
        </div>
        ${this._renderRoosterInhoud(i,"meta","Geen lessen gevonden 🎉")}
      </div>
    `}_renderRoosterMorgenWidget(){const e=this._visibleAfspraken(this._data.afspraken||[]),t=this._getMorgen(),i=e.filter(e=>this._getLocaleDateStr(e.start)===t);return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📅 Rooster Morgen</h3>
          <span class="widget-icon">${i.length}</span>
        </div>
        ${this._renderRoosterInhoud(i,"morgen","Geen lessen morgen 🎉")}
      </div>
    `}_renderWeekSchooltijdenWidget(){const e=(this._data.afspraken||[]).filter(e=>"Les"===e.soort&&!e.is_uitval),t=["Maandag","Dinsdag","Woensdag","Donderdag","Vrijdag"].map((t,i)=>{const s=e.filter(e=>{const t=this._getLocaleDateStr(e.start);if(!t)return!1;const s=new Date(`${t}T12:00:00`).getDay();return(0===s?6:s-1)===i});if(0===s.length)return{name:t,start:null,end:null};const r=s.map(e=>e.start?.substr(11,5)).filter(Boolean).sort(),a=s.map(e=>e.einde?.substr(11,5)).filter(Boolean).sort();return{name:t,start:r[0],end:a[a.length-1]}});return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">Schooltijden per week</h3>
        </div>
        <div class="widget-content">
          ${t.map(e=>T`
            <div class="schoolweek-row">
              <span class="schoolweek-day">${e.name}</span>
              <span class="schoolweek-time">
                ${e.start&&e.end?`${e.start} - ${e.end}`:"Geen lessen"}
              </span>
            </div>
          `)}
        </div>
      </div>
    `}_renderVoortgangscijfersWidget(){const e=(this._data.voortgangscijfers||[]).slice().sort((e,t)=>(t.ingevoerd_op||"").localeCompare(e.ingevoerd_op||""));return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📈 Voortgangscijfers</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        <div class="widget-content">
          ${e.length>0?e.slice(0,10).map(e=>T`
              <div class="cijfer-item" style="${!1===e.is_voldoende?"border-left-color: var(--error-color);":""}">
                <div>
                  <span class="vak">${e.vak?.toUpperCase()}</span>: 
                  <span class="waarde">${e.waarde}</span>
                  ${e.weegfactor?T` <span class="wf">(x${e.weegfactor})</span>`:""}
                  ${e.vrijstelling?T`<span class="badge badge-warning">Vrijstelling</span>`:""}
                </div>
                <div class="tijd">
                  ${e.omschrijving}${e.periode?` · ${e.periode}`:""}
                  ${e.ingevoerd_op?` - ${e.ingevoerd_op.substr(0,10)}`:""}
                </div>
              </div>
            `):T`<div class="empty-state">Nog geen cijfers dit schooljaar</div>`}
        </div>
      </div>
    `}_renderHuiswerkWidget(){const e=(this._data.afspraken||[]).filter(e=>!0===e.is_huiswerk),t=e.filter(e=>!0!==e.is_afgerond),i=e.length-t.length;return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📚 Huiswerk</h3>
          <span class="widget-icon">${t.length}</span>
        </div>
        <div class="widget-content">
          ${t.length>0?t.slice(0,8).map(e=>T`
              <div class="afspraak-item">
                <div>
                  <strong>${e.omschrijving}</strong>
                  ${e.is_online?T`<span class="badge badge-success">💻 Online</span>`:""}
                </div>
                ${e.inhoud?T`<div class="tijd">${e.inhoud}</div>`:""}
                <div class="tijd">📅 ${e.start?.substr(0,10)} · ${this._formatTijd(e.start)}</div>
              </div>
            `):T`<div class="empty-state">Geen open huiswerk 🎉</div>`}
          ${i>0?T`<div class="tijd" style="margin-top: 8px;">✅ ${i} afgerond</div>`:""}
        </div>
      </div>
    `}_renderCijfersWidget(){const e=this._data.cijfers||[];return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">🎓 Recente Cijfers</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        <div class="widget-content">
          ${e.length>0?e.slice(0,5).map(e=>T`
              <div class="cijfer-item">
                <div>
                  <span class="vak">${e.vak?.toUpperCase()}</span>: 
                  <span class="waarde">${e.waarde}</span>
                  ${e.weegfactor?T` <span class="wf">(x${e.weegfactor})</span>`:""}
                </div>
                <div class="tijd">${e.omschrijving} - ${e.ingevoerd_op?.substr(0,10)}</div>
              </div>
            `):T`<div class="empty-state">Geen cijfers beschikbaar</div>`}
        </div>
      </div>
    `}_renderOpdrachtenWidget(){const e=(this._data.opdrachten||[]).filter(e=>!e.ingeleverd_op);return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📝 Open Opdrachten</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        <div class="widget-content">
          ${e.length>0?e.slice(0,5).map(e=>{const t=(new Date(e.inleveren_voor)-new Date)/864e5,i=t<1,s=t<2;return T`
                <div class="opdracht-item" style="${i?"border-left-color: var(--error-color); background: rgba(244, 67, 54, 0.1);":s?"border-left-color: var(--warning-color); background: rgba(255, 152, 0, 0.1);":""}">
                  <div>
                    <strong>${e.titel}</strong> 
                    ${i?T`<span class="badge">SPOED!</span>`:s?T`<span class="badge badge-warning">BIJNA!</span>`:""}
                  </div>
                  <div class="tijd">Vak: ${e.vak?.toUpperCase()}</div>
                  <div class="tijd">📅 ${e.inleveren_voor?.substr(0,16)}</div>
                </div>
              `}):T`<div class="empty-state">Geen open opdrachten ✅</div>`}
        </div>
      </div>
    `}_renderAbsentiesWidget(){const e=(this._data.absenties||[]).slice().sort((e,t)=>(t.start||"").localeCompare(e.start||""));return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">⚠️ Recente Absenties</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        <div class="widget-content">
          ${e.length>0?e.slice(0,5).map(e=>T`
              <div class="afspraak-item" style="${!1===e.geoorloofd?"border-left-color: var(--error-color); background: rgba(244, 67, 54, 0.06);":""}">
                <div>
                  <strong>${e.start?.substr(0,10)}</strong>
                  ${e.lesuur?T`<span class="tijd"> · ${e.lesuur}e uur</span>`:""}
                </div>
                <div>${e.omschrijving}</div>
                <div>
                  ${e.code?T`<span class="badge">${e.code.toUpperCase()}</span>`:""}
                  ${!1===e.geoorloofd?T`<span class="badge">Ongeoorloofd</span>`:T`<span class="badge badge-success">Geoorloofd</span>`}
                </div>
                ${e.afspraak?T`<div class="tijd">${e.afspraak}</div>`:""}
              </div>
            `):T`<div class="empty-state">Geen recente absenties 👍</div>`}
        </div>
      </div>
    `}_renderWijzigingenWidget(){const e=this._data.wijzigingen||[];return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">🔄 Roosterwijzigingen</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        ${this._renderRoosterInhoud(e.slice(-3),"wijzigingen","Geen wijzigingen")}
      </div>
    `}_renderStatsWidget(){return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📊 Overzicht</h3>
          <span class="widget-icon">📈</span>
        </div>
        <div class="widget-content">
          <div class="afspraak-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>📅 Lessen vandaag:</span>
              <strong style="color: var(--accent-color);">${this._data.aantal_afspraken_vandaag||0}</strong>
            </div>
          </div>
          <div class="afspraak-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>📚 Huiswerk open:</span>
              <strong style="color: var(--accent-color);">${this._data.aantal_huiswerk_onafgerond??this._data.aantal_huiswerk??0}</strong>
            </div>
          </div>
          <div class="afspraak-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>✅ Huiswerk afgerond:</span>
              <strong style="color: var(--accent-color);">${this._data.aantal_huiswerk_afgerond||0}</strong>
            </div>
          </div>
          <div class="afspraak-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>🎓 Cijfers:</span>
              <strong style="color: var(--accent-color);">${this._data.cijfers?.length||0}</strong>
            </div>
          </div>
          <div class="afspraak-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>📈 Cijfers dit jaar:</span>
              <strong style="color: var(--accent-color);">${this._data.voortgangscijfers?.length||0}</strong>
            </div>
          </div>
          <div class="afspraak-item">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>📝 Opdrachten:</span>
              <strong style="color: var(--accent-color);">${this._data.opdrachten?.length||0}</strong>
            </div>
          </div>
        </div>
      </div>
    `}_renderVolgendeLesWidget(){return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">⏰ Volgende Les</h3>
          <span class="widget-icon">🕒</span>
        </div>
        <div class="widget-content">
          ${this._data.volgende_afspraak&&"Geen"!==this._data.volgende_afspraak?T`
              <div style="text-align: center; padding: 20px;">
                <div style="font-size: 1.4em; font-weight: bold; color: var(--accent-color); margin-bottom: 8px;">
                  ${this._data.volgende_afspraak}
                </div>
                ${this._data.volgende_vak?T`
                  <div style="font-size: 1.1em; color: var(--primary-text-color); margin-bottom: 16px;">
                    ${this._data.volgende_vak}
                  </div>
                `:""}
                <div style="background: var(--primary-color); color: white; padding: 8px 16px; border-radius: 20px; display: inline-block;">
                  🎯 Komende les
                </div>
              </div>
            `:T`<div class="empty-state">Geen komende lessen 🎉</div>`}
        </div>
      </div>
    `}_renderAanmeldingenWidget(){const e=this._data.aanmeldingen||[];return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">🏫 Aanmeldingen</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        <div class="widget-content">
          ${e.length>0?e.slice(0,3).map(e=>T`
              <div class="afspraak-item">
                <div><strong>${e.start} - ${e.einde}</strong></div>
                <div>${e.studie||""}</div>
                <div class="tijd">${e.lesperiode||""}</div>
              </div>
            `):T`<div class="empty-state">Geen aanmeldingen</div>`}
        </div>
      </div>
    `}_renderActiviteitenWidget(){const e=this._data.activiteiten||[];return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📢 Activiteiten</h3>
          <span class="widget-icon">${e.length}</span>
        </div>
        <div class="widget-content">
          ${e.length>0?e.slice(0,3).map(e=>T`
              <div class="afspraak-item">
                <div><strong>${e.titel}</strong></div>
                <div class="tijd">Zichtbaar: ${e.zichtbaar_vanaf} t/m ${e.zichtbaar_tot}</div>
              </div>
            `):T`<div class="empty-state">Geen activiteiten</div>`}
        </div>
      </div>
    `}_renderSchooltijdenWidget(){const e=this._data.school_start_vandaag||"Geen",t=this._data.school_einde_vandaag||"Geen",i=this._data.lessen_vandaag||[];return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">🏫 Schooltijden Vandaag</h3>
          <span class="widget-icon">${i.length}</span>
        </div>
        <div class="widget-content">
          <div class="afspraak-item" style="border-left: 4px solid var(--success-color);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>⏰ Eerste les:</span>
              <strong style="color: var(--accent-color);">${e}</strong>
            </div>
          </div>
          <div class="afspraak-item" style="border-left: 4px solid var(--warning-color);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>🔔 Laatste les:</span>
              <strong style="color: var(--accent-color);">${t}</strong>
            </div>
          </div>
          ${i.length>0?i.map(e=>T`
            <div class="afspraak-item" style="border-left: 4px solid var(--primary-color);">
              <div><strong>${e.start} - ${e.einde}</strong> ${e.vak?T`<span class="vak">${e.vak}</span>`:""}</div>
              ${e.omschrijving?T`<div>${e.omschrijving}</div>`:""}
              ${e.lokaal?T`<div class="tijd">📍 ${e.lokaal}</div>`:""}
            </div>
          `):T`<div class="empty-state">Geen lessen vandaag 🎉</div>`}
        </div>
      </div>
    `}_renderVolgendeSchooldagWidget(){const e=this._data.volgende_schooldag||"Geen",t=this._data.volgende_schooldag_start||"Geen",i=this._data.volgende_schooldag_einde||"Geen";return T`
      <div class="widget">
        <div class="widget-header">
          <h3 class="widget-title">📆 Volgende Schooldag</h3>
          <span class="widget-icon">→</span>
        </div>
        <div class="widget-content">
          <div class="afspraak-item" style="border-left: 4px solid var(--accent-color);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>📅 Datum:</span>
              <strong style="color: var(--accent-color);">${e}</strong>
            </div>
          </div>
          <div class="afspraak-item" style="border-left: 4px solid var(--success-color);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>⏰ Eerste les:</span>
              <strong style="color: var(--accent-color);">${t}</strong>
            </div>
          </div>
          <div class="afspraak-item" style="border-left: 4px solid var(--warning-color);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>🔔 Laatste les:</span>
              <strong style="color: var(--accent-color);">${i}</strong>
            </div>
          </div>
          ${"Geen"===e?T`<div class="empty-state">Geen komende schooldag gevonden</div>`:""}
        </div>
      </div>
    `}}customElements.get("magister-school-card")||customElements.define("magister-school-card",_e);
