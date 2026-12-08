param([string]$OutputDirectory = 'reports/task013/metadata')
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $OutputDirectory) { throw 'Output already exists' }
# Only PE metadata and IL bytes are read. The game assembly is never loaded for execution.
Add-Type -TypeDefinition @'
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.Reflection;
using System.Reflection.Emit;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;
public class OagMetadata : ISignatureTypeProvider<string, object> {
 MetadataReader r;
 public string GetArrayType(string e, ArrayShape s)=>e+"[rank="+s.Rank+"]";
 public string GetByReferenceType(string e)=>e+"&";
 public string GetFunctionPointerType(MethodSignature<string> s)=>"fnptr";
 public string GetGenericInstantiation(string g, ImmutableArray<string> a)=>g+"<"+string.Join(",",a)+">";
 public string GetGenericMethodParameter(object c,int i)=>"!!"+i;
 public string GetGenericTypeParameter(object c,int i)=>"!"+i;
 public string GetModifiedType(string m,string u,bool b)=>u;
 public string GetPinnedType(string e)=>e;
 public string GetPointerType(string e)=>e+"*";
 public string GetPrimitiveType(PrimitiveTypeCode c)=>c.ToString();
 public string GetSZArrayType(string e)=>e+"[]";
 public string GetTypeFromDefinition(MetadataReader m,TypeDefinitionHandle h,byte k)=>m.GetString(m.GetTypeDefinition(h).Name);
 public string GetTypeFromReference(MetadataReader m,TypeReferenceHandle h,byte k) {var t=m.GetTypeReference(h); return m.GetString(t.Namespace)+"."+m.GetString(t.Name);}
 public string GetTypeFromSpecification(MetadataReader m,object c,TypeSpecificationHandle h,byte k)=>m.GetTypeSpecification(h).DecodeSignature(this,c);
 string Name(EntityHandle h) {
  switch(h.Kind) {
   case HandleKind.TypeDefinition:return GetTypeFromDefinition(r,(TypeDefinitionHandle)h,0);
   case HandleKind.TypeReference:return GetTypeFromReference(r,(TypeReferenceHandle)h,0);
   case HandleKind.TypeSpecification:return GetTypeFromSpecification(r,null,(TypeSpecificationHandle)h,0);
   case HandleKind.FieldDefinition:var f=r.GetFieldDefinition((FieldDefinitionHandle)h);return Name(f.GetDeclaringType())+"::"+r.GetString(f.Name);
   case HandleKind.MethodDefinition:var m=r.GetMethodDefinition((MethodDefinitionHandle)h);return Name(m.GetDeclaringType())+"::"+r.GetString(m.Name);
   case HandleKind.MemberReference:var x=r.GetMemberReference((MemberReferenceHandle)h);return Name(x.Parent)+"::"+r.GetString(x.Name);
   case HandleKind.MethodSpecification:return Name(r.GetMethodSpecification((MethodSpecificationHandle)h).Method);
   default:return h.Kind.ToString();
  }
 }
 public object Inspect(string path) {
  using(var s=File.OpenRead(path)) using(var pe=new PEReader(s)) {
   r=pe.GetMetadataReader();
   var ops=typeof(OpCodes).GetFields(BindingFlags.Public|BindingFlags.Static).Where(f=>f.FieldType==typeof(OpCode)).Select(f=>(OpCode)f.GetValue(null)).ToDictionary(o=>(ushort)o.Value);
   var types=new List<object>();
   foreach(var h in r.TypeDefinitions) {
    var t=r.GetTypeDefinition(h);var n=r.GetString(t.Name);
    if(!System.Text.RegularExpressions.Regex.IsMatch(n,@"^(PortraitUI|AppearanceManager|Beard|Face|Hair|FaceExtra|HairDatabase|FaceDatabase|HairMonoB|FaceMonoB|BeardMonoB|Character|CharacterClass|BattleCharacter|SpriteScriptableObject|SaveDataCharacter|WeaponAppearanceUI|BaseScriptableObject|WeaponAppaeranceUI|BaseArmor|SkinColorStruct|Genders)$"))continue;
    var fields=t.GetFields().Select(fh=>{var f=r.GetFieldDefinition(fh);return new {token=MetadataTokens.GetToken(fh),name=r.GetString(f.Name),type=f.DecodeSignature(this,null),attributes=f.Attributes.ToString()};}).ToArray();
    var methods=new List<object>();
    foreach(var mh in t.GetMethods()) {
     var m=r.GetMethodDefinition(mh);var mn=r.GetString(m.Name);var sig=m.DecodeSignature(this,null);
     var il=new List<object>();
     bool focus=n!="Character"&&n!="BattleCharacter"&&n!="SaveDataCharacter" || System.Text.RegularExpressions.Regex.IsMatch(mn,"Appearance|Portrait|Hair|Face|Beard|Skin|Eye|Gender|Class|Armor|Weapon|Init|init");
     if(m.RelativeVirtualAddress!=0 && focus) {
      var b=pe.GetMethodBody(m.RelativeVirtualAddress).GetILBytes();int p=0;
      while(p<b.Length) {int at=p;ushort code=b[p++];if(code==254)code=(ushort)(0xfe00|b[p++]);var op=ops[code];object val=null;int size=0;
       switch(op.OperandType) {
        case OperandType.InlineNone:break;
        case OperandType.ShortInlineI:val=(sbyte)b[p];size=1;break;
        case OperandType.ShortInlineVar:val=b[p];size=1;break;
        case OperandType.InlineVar:val=BitConverter.ToUInt16(b,p);size=2;break;
        case OperandType.ShortInlineBrTarget:val=p+1+(sbyte)b[p];size=1;break;
        case OperandType.InlineBrTarget:val=p+4+BitConverter.ToInt32(b,p);size=4;break;
        case OperandType.InlineI:val=BitConverter.ToInt32(b,p);size=4;break;
        case OperandType.InlineI8:val=BitConverter.ToInt64(b,p);size=8;break;
        case OperandType.ShortInlineR:val=BitConverter.ToSingle(b,p);size=4;break;
        case OperandType.InlineR:val=BitConverter.ToDouble(b,p);size=8;break;
        case OperandType.InlineSwitch:int count=BitConverter.ToInt32(b,p);size=4+4*count;val=Enumerable.Range(0,count).Select(i=>p+size+BitConverter.ToInt32(b,p+4+i*4)).ToArray();break;
        case OperandType.InlineString:val=r.GetUserString(MetadataTokens.UserStringHandle(BitConverter.ToInt32(b,p)&0xffffff));size=4;break;
        case OperandType.InlineSig:val="signature:"+BitConverter.ToInt32(b,p).ToString("X8");size=4;break;
        default:val=Name(MetadataTokens.EntityHandle(BitConverter.ToInt32(b,p)));size=4;break;
       }
       p+=size;if(p>b.Length)throw new Exception("IL operand overflow");il.Add(new {offset=at,op=op.Name,operand=val});
      }
     }
     methods.Add(new {token=MetadataTokens.GetToken(mh),name=mn,returns=sig.ReturnType,parameters=sig.ParameterTypes.ToArray(),rva=m.RelativeVirtualAddress,il});
    }
    types.Add(new {name=n,token=MetadataTokens.GetToken(h),baseType=Name(t.BaseType),fields,methods});
   }
   return types;
  }
 }
}
'@
$source = '__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data\Managed\Assembly-CSharp.dll'
$result = [OagMetadata]::new().Inspect($source)
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
$result | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath (Join-Path $OutputDirectory 'types.json') -Encoding utf8
@{ source=$source; sha256=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash; bytes=(Get-Item -LiteralPath $source).Length; technique='System.Reflection.Metadata PEReader; metadata signatures and IL instructions; no game assembly execution'; script_sha256=(Get-FileHash -LiteralPath $PSCommandPath).Hash } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $OutputDirectory 'source.json') -Encoding utf8

